"""Prueba decisiva: aislamiento por proceso para la planificacion concurrente."""
import concurrent.futures
import os
import tempfile
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
EJ = BASE / "app_pddl" / "examples"
DOM = (EJ / "dominio.pddl").read_text(encoding="utf-8")


def worker(i):
    # Cada proceso worker corre en su propio directorio temporal (cwd aislado),
    # de modo que cualquier archivo intermedio que escriba Fast Downward no colisione.
    prob = (EJ / f"problema{(i % 3) + 1}.pddl").read_text(encoding="utf-8")
    from unified_planning.io import PDDLReader
    from unified_planning.shortcuts import OneshotPlanner, get_environment
    get_environment().credits_stream = None
    with tempfile.TemporaryDirectory() as d:
        old = os.getcwd()
        os.chdir(d)
        try:
            dp = Path(d) / "d.pddl"
            pp = Path(d) / "p.pddl"
            dp.write_text(DOM, encoding="utf-8")
            pp.write_text(prob, encoding="utf-8")
            problem = PDDLReader().parse_problem(str(dp), str(pp))
            with OneshotPlanner(name="fast-downward") as planner:
                res = planner.solve(problem)
            n = len(res.plan.actions) if res.plan else None
            return (i, res.status.name, n, None)
        except Exception as e:
            return (i, "EXC", None, f"{type(e).__name__}: {e}")
        finally:
            os.chdir(old)


if __name__ == "__main__":
    expected = {1: 8, 2: 17, 0: 29}  # (i%3): problema(i%3+1) -> 0->p1(8)? cuidado
    # i%3: 0->problema1(8), 1->problema2(17), 2->problema3(29)
    esp_por_mod = {0: 8, 1: 17, 2: 29}
    N = 20
    with concurrent.futures.ProcessPoolExecutor(max_workers=os.cpu_count() or 4) as ex:
        out = list(ex.map(worker, range(N)))
    c = Counter()
    bad = []
    for i, st, n, err in out:
        esp = esp_por_mod[i % 3]
        ok = (st.startswith("SOLVED")) and (n == esp)
        c["ok" if ok else "fail"] += 1
        if not ok:
            bad.append((i, st, n, esp, err))
    lines = [f"ProcessPool {N} concurrentes -> ok={c['ok']}, fail={c['fail']}"]
    for b in bad:
        lines.append("  FALLA: " + str(b))
    lines.append("RESULTADO: " + ("OK - aislamiento por proceso resuelve la concurrencia" if c["fail"] == 0 else "AUN FALLA"))
    out_txt = "\n".join(lines) + "\n"
    (BASE / "phase0" / "conc_result.txt").write_text(out_txt, encoding="utf-8")
    print(out_txt)
