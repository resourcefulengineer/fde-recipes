"""
How recipe 12 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.
"""
import csv
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("nextmonth",)

scoring = fde_lib.load("r12_scoring", EX / "evals" / "scoring.py")
# (tickets, truth, checks, today)
RUNS = {None: ("customer/tickets.csv", "evals/truth.json", "evals/checks.json", "2026-12-18"),
        "nextmonth": ("evals/tickets_2027_01.csv", "evals/truth_2027_01.json", "evals/nextmonth.json", "2027-01-31")}


def _analysis(solution):
    path = HERE / "solution" / "top_issues.py" if solution else EX / "analysis" / "top_issues.py"
    return fde_lib.load("r12_solution" if solution else "r12_top_issues", path)


def evaluate(solution=False, mode=None, include_mine=True):
    tfile, truth_file, cfile, today = RUNS[mode]
    with open(EX / tfile, newline="") as f:
        tickets = list(csv.DictReader(f))
    truth = json.loads((EX / truth_file).read_text())
    chks = json.loads((EX / cfile).read_text())
    if include_mine and mode is None:
        mine = (HERE / "solution" if solution else EX / "evals") / "mine.json"
        chks += json.loads(mine.read_text())
    try:
        out = _analysis(solution).analyse([dict(t) for t in tickets], today)
        crash = None
    except Exception as exc:  # noqa: BLE001
        out, crash = {}, f"analysis crashed: {type(exc).__name__}: {exc}"
    results = []
    for chk in chks:
        ok, why = (False, crash) if crash else scoring.run_check(chk, out, truth)
        results.append({"id": chk["id"], "label": scoring.label(chk), "ok": ok, "why": why})
    return results


def tested_facts():
    chks = json.loads((EX / "evals" / "checks.json").read_text())
    chks += json.loads((EX / "evals" / "nextmonth.json").read_text())
    return {c["fact"] for c in chks if c.get("fact")}
