"""
How recipe 02 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.
"""
import copy
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("night",)

checks = fde_lib.load("r02_checks", EX / "evals" / "checks.py")
RETURNS = {r["return_id"]: r for r in json.loads((EX / "customer" / "returns.json").read_text())}


def _cases(mode, solution, include_mine):
    if mode == "night":
        return json.loads((EX / "evals" / "night.json").read_text())
    cases = json.loads((EX / "evals" / "cases.json").read_text())
    if include_mine:
        cases += json.loads(((HERE / "solution" if solution else EX / "evals") / "mine.json").read_text())
    return cases


def evaluate(solution=False, mode=None, include_mine=True):
    path = HERE / "solution" / "triage.py" if solution else EX / "triage.py"
    mod = fde_lib.load("r02_solution_triage" if solution else "r02_your_triage", path)
    results = []
    for c in _cases(mode, solution, include_mine):
        ret = c.get("return_data") or RETURNS[c["return"]]
        try:
            out = mod.triage(copy.deepcopy(ret))
        except Exception as exc:  # noqa: BLE001
            ok, why = False, f"triage crashed: {type(exc).__name__}: {exc}"
        else:
            ok, why = checks.run_case(c, ret, out)
        results.append({"id": c["id"], "label": c.get("group", c["expect"]), "ok": ok, "why": why})
    return results


def tested_facts():
    cases = json.loads((EX / "evals" / "cases.json").read_text())
    cases += json.loads((EX / "evals" / "night.json").read_text())
    return {c["fact"] for c in cases if c.get("fact")}
