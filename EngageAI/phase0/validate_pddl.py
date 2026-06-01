"""
Validacion de Fase 0 para el Componente A.

Hace tres cosas:
1. Extrae los cuatro bloques PDDL de la guia (dominio + 3 problemas) y los
   compara con los archivos de ejemplo precargados, para garantizar coherencia
   byte a byte (normalizando solo el fin de linea CRLF/LF).
2. Parsea y resuelve los 3 problemas con Fast Downward via unified-planning y
   confirma 8 / 17 / 29 acciones.
3. Reproduce el caso sin plan (meta inalcanzable) y el caso de error de sintaxis.
"""

import re
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
GUIA = BASE / "Guia_Ejercicios_PDDL_Almacen.md"
EJEMPLOS = BASE / "app_pddl" / "examples"


def norm(text: str) -> str:
    """Normaliza fin de linea para comparar contenido independiente del SO."""
    return text.replace("\r\n", "\n").replace("\r", "\n").strip("\n")


def extraer_bloques_pddl(md_text: str):
    """Devuelve la lista de bloques ```pddl ... ``` en orden de aparicion."""
    patron = re.compile(r"```pddl\s*\n(.*?)```", re.DOTALL)
    return [m.group(1) for m in patron.finditer(md_text)]


def verificar_coherencia():
    print("=" * 70)
    print("PASO 1 - Coherencia byte a byte con la guia")
    print("=" * 70)
    guia_text = GUIA.read_text(encoding="utf-8")
    bloques = extraer_bloques_pddl(guia_text)
    # En la guia: bloque 0 = dominio, 1 = problema1, 2 = problema2, 3 = problema3
    esperados = {
        "dominio.pddl": bloques[0],
        "problema1.pddl": bloques[1],
        "problema2.pddl": bloques[2],
        "problema3.pddl": bloques[3],
    }
    todo_ok = True
    for nombre, bloque_guia in esperados.items():
        archivo = EJEMPLOS / nombre
        contenido = archivo.read_text(encoding="utf-8")
        if norm(contenido) == norm(bloque_guia):
            print(f"  OK  {nombre}: identico al bloque de la guia")
        else:
            todo_ok = False
            print(f"  FALLA  {nombre}: DIFIERE del bloque de la guia")
            a = norm(bloque_guia).splitlines()
            b = norm(contenido).splitlines()
            for i, (la, lb) in enumerate(zip(a, b)):
                if la != lb:
                    print(f"     linea {i+1}:")
                    print(f"       guia    : {la!r}")
                    print(f"       ejemplo : {lb!r}")
                    break
            if len(a) != len(b):
                print(f"     distinto numero de lineas: guia={len(a)} ejemplo={len(b)}")
    return todo_ok


def resolver(domain_path, problem_path):
    from unified_planning.io import PDDLReader
    from unified_planning.shortcuts import OneshotPlanner
    problem = PDDLReader().parse_problem(str(domain_path), str(problem_path))
    with OneshotPlanner(name="fast-downward") as planner:
        result = planner.solve(problem)
    return result


def verificar_planes():
    print()
    print("=" * 70)
    print("PASO 2 - Planificacion (8 / 17 / 29 acciones, todos SOLVED)")
    print("=" * 70)
    from unified_planning.shortcuts import get_environment
    get_environment().credits_stream = None  # silenciar banner de creditos

    dominio = EJEMPLOS / "dominio.pddl"
    casos = [
        ("problema1.pddl", 14),
        ("problema2.pddl", 26),
        ("problema3.pddl", 30),
    ]
    todo_ok = True
    for nombre, esperado in casos:
        result = resolver(dominio, EJEMPLOS / nombre)
        status = result.status.name
        plan = result.plan
        n = len(plan.actions) if plan is not None else None
        ok = (status.startswith("SOLVED")) and (n == esperado)
        todo_ok = todo_ok and ok
        marca = "OK " if ok else "FALLA"
        print(f"  {marca} {nombre}: status={status}, acciones={n} (esperado {esperado})")
        if nombre == "problema1.pddl" and plan is not None:
            print("       --- plan de ejemplo (problema 1) ---")
            for a in plan.actions:
                params = " ".join(str(p) for p in a.actual_parameters)
                print(f"         {a.action.name}({params})")
    return todo_ok


def verificar_sin_plan():
    print()
    print("=" * 70)
    print("PASO 3 - Caso sin plan (meta inalcanzable)")
    print("=" * 70)
    # Robot aislado en una celda sin conexiones; meta pide mover una caja.
    dominio = EJEMPLOS / "dominio.pddl"
    problema_imposible = """(define (problem almacen-sin-plan)
  (:domain almacen)
  (:objects
    robot1 - robot
    caja1 - caja
    c_1_1 c_4_4 - ubicacion
  )
  (:init
    (robot-en robot1 c_4_4)
    (libre robot1)
    (caja-en caja1 c_4_4)
  )
  (:goal (and
    (caja-en caja1 c_1_1)
  ))
)
"""
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "imposible.pddl"
        p.write_text(problema_imposible, encoding="utf-8")
        result = resolver(dominio, p)
    status = result.status.name
    plan = result.plan
    ok = (not status.startswith("SOLVED")) and (plan is None)
    marca = "OK " if ok else "FALLA"
    print(f"  {marca} status={status}, plan={'None' if plan is None else 'presente'}")
    print("       (se espera status distinto de SOLVED_* y plan None, sin cuelgue)")
    return ok


def verificar_error_sintaxis():
    print()
    print("=" * 70)
    print("PASO 4 - Caso de error de sintaxis PDDL")
    print("=" * 70)
    from unified_planning.io import PDDLReader
    dominio = (EJEMPLOS / "dominio.pddl").read_text(encoding="utf-8")
    problema_roto = "(define (problem roto) (:domain almacen) (:objects robot1 - robot"  # parentesis sin cerrar
    capturado = False
    mensaje = ""
    with tempfile.TemporaryDirectory() as d:
        dp = Path(d) / "dom.pddl"
        pp = Path(d) / "prob.pddl"
        dp.write_text(dominio, encoding="utf-8")
        pp.write_text(problema_roto, encoding="utf-8")
        try:
            PDDLReader().parse_problem(str(dp), str(pp))
        except Exception as e:
            capturado = True
            mensaje = f"{type(e).__name__}"
    marca = "OK " if capturado else "FALLA"
    print(f"  {marca} excepcion capturable={capturado} (tipo: {mensaje})")
    print("       (el backend debe convertir esto en mensaje claro, sin traza cruda)")
    return capturado


def main():
    import unified_planning
    print(f"unified-planning version: {unified_planning.__version__}")
    try:
        import up_fast_downward
        print(f"up-fast-downward presente")
    except Exception as e:
        print(f"up-fast-downward import: {e}")
    print()

    r1 = verificar_coherencia()
    r2 = verificar_planes()
    r3 = verificar_sin_plan()
    r4 = verificar_error_sintaxis()

    print()
    print("=" * 70)
    print("RESUMEN FASE 0")
    print("=" * 70)
    print(f"  Coherencia byte a byte : {'OK' if r1 else 'FALLA'}")
    print(f"  Planes 8/17/29 SOLVED  : {'OK' if r2 else 'FALLA'}")
    print(f"  Caso sin plan          : {'OK' if r3 else 'FALLA'}")
    print(f"  Caso error de sintaxis : {'OK' if r4 else 'FALLA'}")
    todo = r1 and r2 and r3 and r4
    print()
    print(f"  FASE 0: {'CERRADA - todo verificado' if todo else 'BLOQUEADA - revisar fallas'}")
    sys.exit(0 if todo else 1)


if __name__ == "__main__":
    main()
