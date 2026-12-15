"""
How recipe 06 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.
"""
import copy
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("newrole",)

checks = fde_lib.load("r06_checks", EX / "evals" / "checks.py")


def _load(path):
    return json.loads(path.read_text())


def evaluate(solution=False, mode=None, include_mine=True):
    path = HERE / "solution" / "rank.py" if solution else EX / "rank.py"
    # rank.py finds the vendor model next to itself, so ours gets the same one
    mod = fde_lib.load("r06_solution_rank" if solution else "r06_your_rank", path)
    if mode == "newrole":
        data, cases = _load(EX / "evals" / "newrole.json"), _load(EX / "evals" / "newrole_cases.json")
    else:
        data, cases = _load(EX / "customer" / "candidates.json"), _load(EX / "evals" / "cases.json")
        if include_mine:
            cases += _load((HERE / "solution" if solution else EX / "evals") / "mine.json")
    ctx = {"candidates": data["candidates"], "role": data["role"], "rank": mod.rank}
    try:
        ctx["out"] = mod.rank(copy.deepcopy(data["candidates"]), copy.deepcopy(data["role"]))
    except Exception as exc:  # noqa: BLE001
        return [{"id": c["id"], "label": c.get("group", c["check"]), "ok": False,
                 "why": f"rank crashed: {type(exc).__name__}: {exc}"} for c in cases]
    results = []
    for c in cases:
        try:
            ok, why = checks.run_case(ctx, c)
        except Exception as exc:  # noqa: BLE001
            ok, why = False, f"check crashed on your output: {type(exc).__name__}: {exc}"
        results.append({"id": c["id"], "label": c.get("group", c["check"]), "ok": ok, "why": why})
    return results


def tested_facts():
    cases = _load(EX / "evals" / "cases.json") + _load(EX / "evals" / "newrole_cases.json")
    return {c["fact"] for c in cases if c.get("fact")}
