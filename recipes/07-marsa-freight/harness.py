"""
How recipe 07 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.
"""
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("nextbatch",)

checks = fde_lib.load("r07_checks", EX / "evals" / "checks.py")


def _reader(solution):
    path = HERE / "solution" / "extract.py" if solution else EX / "reader" / "extract.py"
    return fde_lib.load("r07_solution" if solution else "r07_extract", path)


def _cases(mode, solution, include_mine):
    if mode == "nextbatch":
        return json.loads((EX / "evals" / "nextbatch.json").read_text())
    cases = json.loads((EX / "evals" / "cases.json").read_text())
    if include_mine:
        mine = (HERE / "solution" if solution else EX / "evals") / "mine.json"
        cases += json.loads(mine.read_text())
    return cases


def evaluate(solution=False, mode=None, include_mine=True):
    reader = _reader(solution)
    results = []
    for case in _cases(mode, solution, include_mine):
        try:
            out = reader.read_document(checks.text_of(case))
        except Exception as exc:  # noqa: BLE001
            ok, why = False, f"reader crashed: {type(exc).__name__}: {exc}"
        else:
            ok, why = checks.run_case(case, out)
        results.append({"id": case["id"], "label": checks.label(case), "ok": ok, "why": why})
    return results


def tested_facts():
    cases = json.loads((EX / "evals" / "cases.json").read_text())
    cases += json.loads((EX / "evals" / "nextbatch.json").read_text())
    return {c["fact"] for c in cases if c.get("fact")}
