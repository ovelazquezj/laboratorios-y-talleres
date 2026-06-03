"""
Aplicacion FastAPI - App Web PDDL: Editor y Planificador de Almacen 4x4.

Rutas:
  GET  /            -> sirve frontend/index.html
  GET  /css/*       -> estaticos CSS
  GET  /js/*        -> estaticos JS
  GET  /vendor/*    -> librerias locales del frontend
  GET  /api/examples -> dominio + 4 problemas leidos de examples/
  POST /api/plan     -> parsear PDDL, resolver con Fast Downward, devolver plan

Concurrencia (RNF-02, 20-40 clientes) - DECISION VERIFICADA EN INTEGRACION:
  El motor fast-downward de unified-planning NO es seguro para ejecutarse de forma
  concurrente dentro de un mismo proceso (varias planificaciones simultaneas en hilos
  producen resultados corruptos, "unsolvable" espurios y errores de decodificacion,
  porque Fast Downward escribe archivos intermedios en el directorio de trabajo).
  Por eso cada planificacion se ejecuta en un PROCESO worker dedicado mediante un
  ProcessPoolExecutor; cada worker aisla su directorio de trabajo (ver planner.py).
  El handler de /api/plan es `async def` y delega el trabajo pesado al pool con
  loop.run_in_executor, de modo que el event loop nunca se bloquea y varias
  planificaciones corren en paralelo en procesos separados.

Rutas robustas:
  BASE apunta a la carpeta app_pddl/ (padre de backend/). Funciona tanto en desarrollo
  local como en Docker con WORKDIR /app y la estructura /app/backend, /app/frontend,
  /app/examples (alli __file__ = /app/backend/main.py -> BASE = /app).
"""

import asyncio
import os
from concurrent.futures import ProcessPoolExecutor
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from .schemas import (
    PlanRequest,
    RespuestaPlanOk,
    RespuestaError,
    RespuestaExamples,
    ProblemaEjemplo,
)
from .planner import planificar, init_worker

# BASE = carpeta app_pddl/ en desarrollo; /app en Docker con WORKDIR /app y backend/ dentro.
BASE = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE / "frontend"
EXAMPLES_DIR = BASE / "examples"

# Pool de procesos para planificacion concurrente (se crea en el lifespan).
_executor = None


def _num_workers() -> int:
    """Numero de procesos worker. Configurable via PLANNER_WORKERS; por defecto segun CPU."""
    try:
        n = int(os.environ.get("PLANNER_WORKERS", "0"))
    except ValueError:
        n = 0
    if n > 0:
        return n
    cpu = os.cpu_count() or 4
    return max(2, min(cpu, 8))


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Crea el ProcessPoolExecutor al arrancar y lo cierra al apagar."""
    global _executor
    _executor = ProcessPoolExecutor(max_workers=_num_workers(), initializer=init_worker)
    try:
        yield
    finally:
        if _executor is not None:
            _executor.shutdown(wait=True)
            _executor = None


app = FastAPI(
    title="Planificador PDDL - Almacen 4x4",
    description="Editor y planificador PDDL para el taller de IA de Global University.",
    version="1.0.0",
    lifespan=lifespan,
)


# ---- Montaje de archivos estaticos del frontend ----
# Se monta solo si el directorio existe; si el frontend aun no esta listo, las rutas
# de la API siguen funcionando.

def _montar_estaticos():
    for ruta_url, subdir in [("/css", "css"), ("/js", "js"), ("/vendor", "vendor")]:
        directorio = FRONTEND_DIR / subdir
        if directorio.exists():
            app.mount(ruta_url, StaticFiles(directory=str(directorio)), name=subdir)

_montar_estaticos()


# ---- Endpoint raiz: sirve el frontend ----

@app.get("/", include_in_schema=False)
async def raiz():
    """Devuelve la pagina principal del frontend."""
    index = FRONTEND_DIR / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return HTMLResponse(
        "<!DOCTYPE html><html lang='es'><head><meta charset='UTF-8'>"
        "<title>Planificador PDDL - Almacen 4x4</title></head><body>"
        "<h1>Backend operativo</h1>"
        "<p>El frontend aun no esta disponible. La API esta en <a href='/docs'>/docs</a>.</p>"
        "</body></html>"
    )


# ---- GET /api/examples ----

@app.get("/api/examples", response_model=RespuestaExamples)
async def obtener_ejemplos():
    """
    Devuelve el dominio y los 4 problemas leidos de examples/.
    Los archivos son la fuente unica de verdad; no hay PDDL incrustado en codigo.
    """
    dominio_texto = (EXAMPLES_DIR / "dominio.pddl").read_text(encoding="utf-8")
    problemas = [
        ProblemaEjemplo(
            id="p1",
            nombre="Problema 1 - una caja",
            problema=(EXAMPLES_DIR / "problema1.pddl").read_text(encoding="utf-8"),
        ),
        ProblemaEjemplo(
            id="p2",
            nombre="Problema 2 - dos cajas",
            problema=(EXAMPLES_DIR / "problema2.pddl").read_text(encoding="utf-8"),
        ),
        ProblemaEjemplo(
            id="p3",
            nombre="Problema 3 - tres cajas",
            problema=(EXAMPLES_DIR / "problema3.pddl").read_text(encoding="utf-8"),
        ),
        ProblemaEjemplo(
            id="p4",
            nombre="Problema 4 - cuatro cajas",
            problema=(EXAMPLES_DIR / "problema4.pddl").read_text(encoding="utf-8"),
        ),
    ]
    return RespuestaExamples(dominio=dominio_texto, problemas=problemas)


# ---- POST /api/plan ----

@app.post("/api/plan")
async def resolver_plan(request: PlanRequest):
    """
    Recibe dominio y problema PDDL, invoca Fast Downward en un proceso worker y devuelve
    el plan o un error claro.

    Codigos HTTP:
      200 -> exito, sin_plan o error_sintaxis (el frontend lee los campos `ok` y `tipo`).
      422 -> cuerpo invalido (campo faltante), gestionado automaticamente por FastAPI/Pydantic.
      500 -> nunca por entrada del usuario; solo por fallos internos imprevistos.
    """
    loop = asyncio.get_running_loop()
    resultado = await loop.run_in_executor(
        _executor, planificar, request.dominio, request.problema
    )
    if resultado.get("ok"):
        return RespuestaPlanOk(**resultado)
    return RespuestaError(**resultado)
