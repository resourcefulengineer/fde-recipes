"""
How recipe 04 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.
"""
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("november",)

checks = fde_lib.load("r04_checks", EX / "evals" / "checks.py")


def _load(name):
    return json.loads((EX / "evals" / name).read_text())


def _cases(mode, solution, include_mine):
    if mode == "november":
        return _load("november.json")
    cases = _load("fixtures.json") + _load("october.json")
    if include_mine:
        cases += json.loads(((HERE / "solution" if solution else EX / "evals") / "mine.json").read_text())
    return cases


def evaluate(solution=False, mode=None, include_mine=True):
    path = HERE / "solution" / "baseline.py" if solution else EX / "baseline.py"
    mod = fde_lib.load("r04_solution_baseline" if solution else "r04_your_baseline", path)
    results = []
    for c in _cases(mode, solution, include_mine):
        try:
            out = mod.baseline(checks.rows_for(c))
        except Exception as exc:  # noqa: BLE001
            ok, why = False, f"baseline crashed: {type(exc).__name__}: {exc}"
        else:
            ok, why = checks.run_case(c, out)
        results.append({"id": c["id"], "label": c.get("group", "baseline"), "ok": ok, "why": why})
    return results


def tested_facts():
    cases = _load("fixtures.json") + _load("october.json") + _load("november.json")
    return {c["fact"] for c in cases if c.get("fact")}
