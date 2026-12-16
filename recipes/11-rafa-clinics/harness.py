"""
How recipe 11 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.
"""
import csv
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("nextweek",)
TODAY = {None: "2026-12-18", "nextweek": "2026-12-25"}

checks = fde_lib.load("r11_checks", EX / "evals" / "checks.py")


def _load(folder):
    j = lambda n: json.loads((folder / n).read_text())  # noqa: E731
    with open(folder / "recycled_numbers.csv", newline="") as f:
        recycled = list(csv.DictReader(f))
    return j("appointments.json"), j("patients.json"), j("consents.json"), recycled


def _pipeline(solution):
    path = HERE / "solution" / "pipeline.py" if solution else EX / "reminders" / "pipeline.py"
    return fde_lib.load("r11_solution" if solution else "r11_pipeline", path)


def evaluate(solution=False, mode=None, include_mine=True):
    appts, patients, consents, recycled = _load(EX / "customer")
    if mode == "nextweek":
        appts, more_p, more_c, more_r = _load(EX / "evals" / "nextweek")
        patients, consents, recycled = patients + more_p, consents + more_c, recycled + more_r
        cases = json.loads((EX / "evals" / "nextweek.json").read_text())
    else:
        cases = json.loads((EX / "evals" / "cases.json").read_text())
        if include_mine:
            mine = (HERE / "solution" if solution else EX / "evals") / "mine.json"
            cases += json.loads(mine.read_text())
    branches = json.loads((EX / "customer" / "branches.json").read_text())
    departments = json.loads((EX / "customer" / "departments.json").read_text())
    try:
        out = _pipeline(solution).build_outbox(appts, patients, consents, recycled, branches, departments,
                                                TODAY[mode])
        crash = None
    except Exception as exc:  # noqa: BLE001
        out, crash = {}, f"pipeline crashed: {type(exc).__name__}: {exc}"
    by_id = {a["id"]: a for a in appts}
    results = []
    for case in cases:
        ok, why = (False, crash) if crash else checks.run_case(case, out, by_id)
        results.append({"id": case["id"], "label": checks.label(case), "ok": ok, "why": why})
    return results


def tested_facts():
    cases = json.loads((EX / "evals" / "cases.json").read_text())
    cases += json.loads((EX / "evals" / "nextweek.json").read_text())
    return {c["fact"] for c in cases if c.get("fact")}
