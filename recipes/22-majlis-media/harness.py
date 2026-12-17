"""
How recipe 22 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.

A written recipe: the checks read exercise/note.md. They test structure and whether the
facts from the call are there. The real grade is a review.
"""
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
DOC = "note.md"
MODES = ("forwarded",)

engine = fde_lib.load("r22_checks", EX / "evals" / "checks.py")


def _specs(mode, solution, include_mine):
    specs = [s for s in json.loads((EX / "evals" / "checks.json").read_text()) if s.get("mode") == mode]
    if include_mine and mode is None:
        mine = (HERE / "solution" if solution else EX / "evals") / "mine.json"
        specs += json.loads(mine.read_text())
    return specs


def evaluate(solution=False, mode=None, include_mine=True):
    md = ((HERE / "solution") if solution else EX).joinpath(DOC).read_text()
    results = []
    for spec in _specs(mode, solution, include_mine):
        ok, why = engine.run(spec, md)
        results.append({"id": spec["id"], "label": spec.get("label", "mine"), "ok": ok, "why": why})
    return results


def tested_facts():
    return {s["fact"] for s in json.loads((EX / "evals" / "checks.json").read_text()) if s.get("fact")}
