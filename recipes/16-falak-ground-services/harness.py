"""
How recipe 16 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.
"""
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
CUST = EX / "customer"
MODES = ("nextweek",)

model = fde_lib.load("r16_summariser", CUST / "summariser.py")
checks = fde_lib.load("r16_checks", EX / "evals" / "checks.py")


def _read(p):
    return json.loads(p.read_text())


def _handover(solution):
    where = HERE / "solution" if solution else EX / "handover"
    return fde_lib.load("r16_solution_handover" if solution else "r16_your_handover", where / "handover.py")


def run_week(mod, week):
    equipment = _read(CUST / "equipment.json")
    state, out = {}, []
    for shift in week:
        state, lines = mod.handover(state, json.loads(json.dumps(shift)), model.summarise, dict(equipment))
        out.append([str(l) for l in lines])
    return out


def evaluate(solution=False, mode=None, include_mine=True):
    if mode == "nextweek":
        week = _read(CUST / "nextweek.json")["shifts"]
        cases = _read(EX / "evals" / "nextweek_cases.json")
    else:
        week = _read(CUST / "week.json")["shifts"]
        cases = _read(EX / "evals" / "cases.json")
        if include_mine:
            cases += _read((HERE / "solution" if solution else EX / "evals") / "mine.json")
    try:
        handovers, crashed = run_week(_handover(solution), week), None
    except Exception as exc:  # noqa: BLE001
        handovers, crashed = None, f"crashed: {type(exc).__name__}: {exc}"
    results = []
    for c in cases:
        ok, why = (False, crashed) if crashed else checks.judge(c, handovers, week)
        results.append({"id": c["id"], "label": checks.label(c), "ok": ok, "why": why})
    return results


def tested_facts():
    cases = _read(EX / "evals" / "cases.json") + _read(EX / "evals" / "nextweek_cases.json")
    return {c["fact"] for c in cases if c.get("fact")}
