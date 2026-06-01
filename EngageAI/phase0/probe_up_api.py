"""
Sonda de la API de unified-planning para extraer, del problema ya parseado:
  - estado inicial: posicion del robot y de cada caja
  - metas: caja -> celda objetivo
  - parametros de cada accion del plan (nombres limpios de objetos)
Esto fija el contrato de datos para la animacion sin adivinar APIs.
"""
from pathlib import Path
from unified_planning.io import PDDLReader
from unified_planning.shortcuts import OneshotPlanner, get_environment

get_environment().credits_stream = None

BASE = Path(__file__).resolve().parent.parent
EJ = BASE / "app_pddl" / "examples"

problem = PDDLReader().parse_problem(str(EJ / "dominio.pddl"), str(EJ / "problema3.pddl"))

print("=== initial_values: claves (fluent aplicado) y su valor ===")
ini = problem.initial_values
robot_pos = {}
caja_pos = {}
for fnode, val in ini.items():
    if not val.is_bool_constant():
        continue
    if not val.bool_constant_value():
        continue
    fluent = fnode.fluent()
    name = fluent.name
    args = [str(a) for a in fnode.args]
    if name == "robot-en":
        robot_pos[args[0]] = args[1]
    elif name == "caja-en":
        caja_pos[args[0]] = args[1]

print("robot_pos:", robot_pos)
print("caja_pos :", caja_pos)

print("\n=== metas (goals) ===")
metas = []
for g in problem.goals:
    # cada goal es un FNode; los goals del problema vienen como conjuncion -> lista
    nodes = g.args if g.is_and() else [g]
    for node in nodes:
        if node.is_fluent_exp() and node.fluent().name == "caja-en":
            a = [str(x) for x in node.args]
            metas.append({"caja": a[0], "celda": a[1]})
print("metas:", metas)

print("\n=== plan: nombre y parametros limpios ===")
with OneshotPlanner(name="fast-downward") as planner:
    result = planner.solve(problem)
for i, a in enumerate(result.plan.actions[:5]):
    params = [str(p) for p in a.actual_parameters]
    print(f"  {i}: {a.action.name} {params}")
print(f"  ... total {len(result.plan.actions)} acciones")
