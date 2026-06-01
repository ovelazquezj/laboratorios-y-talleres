"""QA independiente del backend (orquestador). Usa TestClient y los archivos reales."""
import sys
from pathlib import Path
from fastapi.testclient import TestClient

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "app_pddl"))
from backend.main import app  # noqa: E402

EJ = BASE / "app_pddl" / "examples"
client = TestClient(app)

ok_total = True

# GET /api/examples
r = client.get("/api/examples")
data = r.json()
cond = r.status_code == 200 and "dominio" in data and len(data["problemas"]) == 3
ok_total &= cond
print(f"GET /api/examples: {r.status_code}, problemas={len(data.get('problemas', []))} -> {'OK' if cond else 'FALLA'}")

dominio = (EJ / "dominio.pddl").read_text(encoding="utf-8")

# POST /api/plan con los 3 problemas reales
for nombre, esperado in [("problema1.pddl", 8), ("problema2.pddl", 17), ("problema3.pddl", 29)]:
    prob = (EJ / nombre).read_text(encoding="utf-8")
    r = client.post("/api/plan", json={"dominio": dominio, "problema": prob})
    d = r.json()
    cond = r.status_code == 200 and d.get("ok") and d.get("num_acciones") == esperado
    ok_total &= cond
    print(f"POST /api/plan {nombre}: status={r.status_code}, ok={d.get('ok')}, num_acciones={d.get('num_acciones')} (esp {esperado}) -> {'OK' if cond else 'FALLA'}")
    # validar forma del estado_inicial y metas
    if d.get("ok"):
        ei = d.get("estado_inicial", {})
        assert "robot" in ei and "cajas" in ei, "estado_inicial mal formado"
        assert isinstance(d.get("metas"), list) and len(d["metas"]) >= 1, "metas mal formadas"

# Caso sin plan
prob_imposible = """(define (problem sp)
  (:domain almacen)
  (:objects robot1 - robot caja1 - caja c_1_1 c_4_4 - ubicacion)
  (:init (robot-en robot1 c_4_4) (libre robot1) (caja-en caja1 c_4_4))
  (:goal (and (caja-en caja1 c_1_1))))
"""
r = client.post("/api/plan", json={"dominio": dominio, "problema": prob_imposible})
d = r.json()
cond = r.status_code == 200 and d.get("ok") is False and d.get("tipo") == "sin_plan"
ok_total &= cond
print(f"POST /api/plan sin_plan: status={r.status_code}, tipo={d.get('tipo')} -> {'OK' if cond else 'FALLA'}")

# Caso error de sintaxis (parentesis sin cerrar)
prob_roto = "(define (problem roto) (:domain almacen) (:objects robot1 - robot"
r = client.post("/api/plan", json={"dominio": dominio, "problema": prob_roto})
d = r.json()
cond = r.status_code == 200 and d.get("ok") is False and d.get("tipo") == "error_sintaxis"
ok_total &= cond
print(f"POST /api/plan error_sintaxis: status={r.status_code}, tipo={d.get('tipo')} -> {'OK' if cond else 'FALLA'}")
print(f"  mensaje: {d.get('mensaje')}")

# Servidor sigue vivo tras el error
r = client.get("/api/examples")
cond = r.status_code == 200
ok_total &= cond
print(f"Servidor vivo tras error: {r.status_code} -> {'OK' if cond else 'FALLA'}")

# Body invalido -> 422
r = client.post("/api/plan", json={"dominio": "x"})
cond = r.status_code == 422
ok_total &= cond
print(f"Body invalido (falta problema): status={r.status_code} (esp 422) -> {'OK' if cond else 'FALLA'}")

print()
print("QA BACKEND:", "OK - todo correcto" if ok_total else "FALLA - revisar")
sys.exit(0 if ok_total else 1)
