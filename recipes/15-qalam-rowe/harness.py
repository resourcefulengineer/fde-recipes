"""
How recipe 15 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.
"""
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
CUST = EX / "customer"
MODES = ("today",)

index_mod = fde_lib.load("r15_search_index", CUST / "search_index.py")
checks = fde_lib.load("r15_checks", EX / "evals" / "checks.py")


def _read(path):
    return json.loads(path.read_text())


def _search(solution):
    where = HERE / "solution" if solution else EX / "search"
    return fde_lib.load("r15_solution_search" if solution else "r15_your_search", where / "search.py")


def _cases(mode, solution, include_mine):
    if mode == "today":
        return _read(EX / "evals" / "today.json")
    cases = _read(EX / "evals" / "cases.json")
    if include_mine:
        cases += _read((HERE / "solution" if solution else EX / "evals") / "mine.json")
    return cases


def evaluate(solution=False, mode=None, include_mine=True):
    docs, users = _read(CUST / "docs.json"), _read(CUST / "users.json")
    at_2am = _read(CUST / "walls.json")
    # --today: Fiona's team walled off Dune at 3pm. The index still has last night's walls.
    now = _read(CUST / "walls_today.json") if mode == "today" else at_2am
    index = index_mod.SearchIndex(docs, at_2am, users)
    search = _search(solution)
    results = []
    for c in _cases(mode, solution, include_mine):
        try:
            out = search.search(c["user"], c["query"], index, json.loads(json.dumps(now)), users)
            ok, why = checks.judge(c, out, docs, now)
        except Exception as exc:  # noqa: BLE001
            ok, why = False, f"crashed: {type(exc).__name__}: {exc}"
        results.append({"id": c["id"], "label": checks.label(c), "ok": ok, "why": why})
    return results


def tested_facts():
    cases = _read(EX / "evals" / "cases.json") + _read(EX / "evals" / "today.json")
    return {c["fact"] for c in cases if c.get("fact")}
