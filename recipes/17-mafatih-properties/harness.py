"""
How recipe 17 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.
"""
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("nextweek",)

checks = fde_lib.load("r17_checks", EX / "evals" / "checks.py")


def _read(p):
    return json.loads(p.read_text())


def _detect(solution):
    where = HERE / "solution" if solution else EX / "router"
    return fde_lib.load("r17_solution_detect" if solution else "r17_your_detect", where / "detect.py")


def evaluate(solution=False, mode=None, include_mine=True):
    if mode == "nextweek":
        leads = _read(EX / "evals" / "nextweek.json")
    else:
        leads = _read(EX / "evals" / "leads.json")
        if include_mine:
            leads += _read((HERE / "solution" if solution else EX / "evals") / "mine.json")
    detect = _detect(solution)
    results, outcomes = [], []
    for lead in leads:
        try:
            ok, why = checks.check_lead(lead, detect.detect(lead["msg"]))
        except Exception as exc:  # noqa: BLE001
            ok, why = False, f"crashed: {type(exc).__name__}: {exc}"
        outcomes.append(ok)
        results.append({"id": lead["id"], "lang": lead["lang"], "label": lead.get("group", "mine"), "ok": ok, "why": why})
    for row in checks.per_desk(leads, outcomes):
        results.append({"id": "D-" + row["lang"], "lang": row["lang"], "label": "desk_gets_90pct", "ok": row["ok"], "why": row["why"]})
    return results


def tested_facts():
    leads = _read(EX / "evals" / "leads.json") + _read(EX / "evals" / "nextweek.json")
    return {l["fact"] for l in leads if l.get("fact")} | {"per-desk"}

