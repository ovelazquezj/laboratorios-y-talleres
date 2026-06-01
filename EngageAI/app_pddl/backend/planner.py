"""
Logica pura de planificacion PDDL.

Responsabilidades:
  - Escribir dominio y problema a un directorio temporal aislado por peticion (RF-09).
  - Parsear con PDDLReader y resolver con Fast Downward.
  - Extraer plan, estado inicial y metas usando los patrones verificados en phase0/probe_up_api.py.
  - Devolver dicts estructurados listos para los modelos Pydantic.
  - Manejar errores de sintaxis (pyparsing.ParseException) y caso sin plan sin volcar trazas.

No tiene estado global ni cache entre peticiones: cada llamada a planificar() es independiente.
"""

import os
import tempfile
from pathlib import Path
from typing import Any, Dict

# Silenciar el banner de creditos de unified-planning al importar este modulo.
from unified_planning.shortcuts import get_environment
get_environment().credits_stream = None


def init_worker():
    """
    Inicializador de cada proceso worker del ProcessPoolExecutor.

    Pre-resuelve e instancia el motor fast-downward una vez por proceso para que la
    primera peticion real no pague el costo de arranque del motor. Silencia tambien el
    banner de creditos en el proceso hijo. Cualquier fallo aqui es no fatal: la primera
    peticion simplemente pagara el costo de arranque.
    """
    try:
        get_environment().credits_stream = None
        from unified_planning.shortcuts import OneshotPlanner
        with OneshotPlanner(name="fast-downward"):
            pass
    except Exception:
        pass


def planificar(dominio_texto: str, problema_texto: str) -> Dict[str, Any]:
    """
    Parsea el PDDL recibido, invoca Fast Downward y devuelve un dict con la respuesta.

    Devuelve uno de estos formatos (corresponden a los modelos en schemas.py):

    Exito:
        {
            "ok": True,
            "status": "SOLVED_SATISFICING",
            "num_acciones": N,
            "plan": [...],
            "estado_inicial": {...},
            "metas": [...]
        }

    Sin plan (RF-07):
        {"ok": False, "tipo": "sin_plan", "mensaje": "..."}

    Error de sintaxis (RF-08):
        {"ok": False, "tipo": "error_sintaxis", "mensaje": "..."}
    """
    # Aislar por peticion: cada llamada usa su propio directorio temporal.
    # Ademas se hace os.chdir a ese directorio durante el parseo y la planificacion,
    # porque Fast Downward escribe archivos intermedios en el directorio de trabajo;
    # sin aislamiento de cwd, dos planificaciones SIMULTANEAS colisionan (resultados
    # corruptos, "unsolvable" espurios, errores de decodificacion). Por eso esta funcion
    # esta disenada para ejecutarse en un PROCESO worker dedicado (ver backend/main.py):
    # os.chdir es seguro porque cada proceso atiende una sola tarea a la vez, y se
    # restaura el cwd original en el finally.
    old_cwd = os.getcwd()
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        dom_path = tmp / "dominio.pddl"
        prob_path = tmp / "problema.pddl"
        dom_path.write_text(dominio_texto, encoding="utf-8")
        prob_path.write_text(problema_texto, encoding="utf-8")

        try:
            os.chdir(tmpdir)

            # --- Fase 1: parseo ---
            try:
                from unified_planning.io import PDDLReader
                problem = PDDLReader().parse_problem(str(dom_path), str(prob_path))
            except Exception as e:
                # pyparsing.ParseException es la excepcion principal para PDDL invalido,
                # pero capturamos Exception general como red de seguridad.
                # Se muestra un resumen corto del error, nunca la traza completa.
                resumen = _resumir_error(e)
                return {
                    "ok": False,
                    "tipo": "error_sintaxis",
                    "mensaje": (
                        "El PDDL tiene un error de sintaxis. "
                        "Revisa los parentesis: cada ( necesita su ). "
                        f"Detalle: {resumen}."
                    ),
                }

            # --- Fase 2: extraccion de estado inicial y metas (antes de planificar) ---
            # Patrones verificados en phase0/probe_up_api.py:
            estado_inicial = _extraer_estado_inicial(problem)
            metas = _extraer_metas(problem)

            # --- Fase 3: planificacion ---
            try:
                from unified_planning.shortcuts import OneshotPlanner
                with OneshotPlanner(name="fast-downward") as planner:
                    result = planner.solve(problem)
            except Exception:
                # Error interno del planificador (no del usuario); tratar como sin_plan
                # para no volcar trazas al cliente.
                return {
                    "ok": False,
                    "tipo": "sin_plan",
                    "mensaje": "No existe un plan para esta meta.",
                }

            # --- Evaluacion del resultado ---
            # RF-07: sin plan cuando el status no empieza con "SOLVED" o el plan es None.
            if result.plan is None or not result.status.name.startswith("SOLVED"):
                return {
                    "ok": False,
                    "tipo": "sin_plan",
                    "mensaje": "No existe un plan para esta meta.",
                }

            # --- Extraccion del plan ---
            acciones = []
            for indice, a in enumerate(result.plan.actions):
                nombre = a.action.name
                parametros = [str(p) for p in a.actual_parameters]
                texto = f"{nombre}({', '.join(parametros)})"
                acciones.append({
                    "indice": indice,
                    "nombre": nombre,
                    "parametros": parametros,
                    "texto": texto,
                })

            return {
                "ok": True,
                "status": result.status.name,
                "num_acciones": len(acciones),
                "plan": acciones,
                "estado_inicial": estado_inicial,
                "metas": metas,
            }
        finally:
            os.chdir(old_cwd)


def _extraer_estado_inicial(problem) -> Dict[str, Any]:
    """
    Extrae posicion del robot y de las cajas del estado inicial del problema.

    Patron verificado en phase0/probe_up_api.py:
      problem.initial_values -> dict FNode:FNode
        filtrar val.is_bool_constant() and val.bool_constant_value()
        fnode.fluent().name in {"robot-en","caja-en"}
        [str(a) for a in fnode.args]
    """
    robot_pos: Dict[str, str] = {}
    caja_pos: Dict[str, str] = {}

    for fnode, val in problem.initial_values.items():
        if not val.is_bool_constant():
            continue
        if not val.bool_constant_value():
            continue
        nombre_fluente = fnode.fluent().name
        args = [str(a) for a in fnode.args]
        if nombre_fluente == "robot-en":
            # args[0] = id del robot, args[1] = celda
            robot_pos[args[0]] = args[1]
        elif nombre_fluente == "caja-en":
            # args[0] = id de la caja, args[1] = celda
            caja_pos[args[0]] = args[1]

    # Tomar el primer robot encontrado (el dominio tiene uno solo)
    if robot_pos:
        robot_id, robot_celda = next(iter(robot_pos.items()))
    else:
        robot_id, robot_celda = "robot1", "c_4_4"

    cajas = [{"id": cid, "celda": celda} for cid, celda in sorted(caja_pos.items())]

    return {
        "robot": {"id": robot_id, "celda": robot_celda},
        "cajas": cajas,
    }


def _extraer_metas(problem) -> list:
    """
    Extrae las metas de tipo caja-en del problema.

    Patron verificado en phase0/probe_up_api.py:
      problem.goals -> lista de FNode
        si g.is_and() usar g.args
        node.is_fluent_exp() and node.fluent().name == "caja-en"
        [str(x) for x in node.args]
    """
    metas = []
    for g in problem.goals:
        nodos = g.args if g.is_and() else [g]
        for nodo in nodos:
            if nodo.is_fluent_exp() and nodo.fluent().name == "caja-en":
                args = [str(x) for x in nodo.args]
                metas.append({"caja": args[0], "celda": args[1]})
    return metas


def _resumir_error(exc: Exception) -> str:
    """
    Genera un resumen corto y legible de la excepcion de parseo.
    Nunca devuelve la traza completa.
    """
    mensaje = str(exc)
    # Limitar la longitud para evitar exponer detalles internos extensos.
    if len(mensaje) > 200:
        mensaje = mensaje[:200] + "..."
    # Eliminar saltos de linea para que el JSON sea limpio.
    mensaje = mensaje.replace("\n", " ").replace("\r", "").strip()
    return mensaje
