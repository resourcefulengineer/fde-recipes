"""
How recipe 09 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.

Each mode replays one ordering day: the forecast only sees the history up to then.
"""
import csv
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("nextyear",)

scoring = fde_lib.load("r09_scoring", EX / "evals" / "scoring.py")
# (history up to, window start, window end, truth, checks)
RUNS = {None: ("2025-12-15", "2026-02-11", "2026-03-19", "truth_2026.json", "checks.json"),
        "nextyear": ("2026-12-15", "2027-02-01", "2027-03-09", "truth_2027.json", "nextyear.json")}


def _csv(name, cutoff, num):
    with open(EX / "customer" / name, newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["date"] <= cutoff]
    for r in rows:
        r[num] = int(r[num])
    return rows


def _model(solution):
    path = HERE / "solution" / "forecast.py" if solution else EX / "forecast" / "forecast.py"
    return fde_lib.load("r09_solution" if solution else "r09_forecast", path)


def evaluate(solution=False, mode=None, include_mine=True):
    cutoff, start, end, truth_file, checks_file = RUNS[mode]
    truth = json.loads((EX / "evals" / truth_file).read_text())
    chks = json.loads((EX / "evals" / checks_file).read_text())
    if include_mine:
        mine = (HERE / "solution" if solution else EX / "evals") / "mine.json"
        chks += [c for c in json.loads(mine.read_text()) if c.get("mode") == mode]
    sales = _csv("sales.csv", cutoff, "units_sold")
    stock = _csv("stock.csv", cutoff, "closing_stock")
    with open(EX / "customer" / "ramadan.csv", newline="") as f:
        ramadan = [{**r, "year": int(r["year"])} for r in csv.DictReader(f)]
    try:
        fc = _model(solution).forecast(sales, stock, ramadan, start, end)
        crash = None
    except Exception as exc:  # noqa: BLE001
        fc, crash = {}, f"forecast crashed: {type(exc).__name__}: {exc}"
    results = []
    for chk in chks:
        ok, why = (False, crash) if crash else scoring.run_check(chk, fc, truth)
        results.append({"id": chk["id"], "label": scoring.label(chk), "ok": ok, "why": why})
    return results


def tested_facts():
    chks = json.loads((EX / "evals" / "checks.json").read_text())
    chks += json.loads((EX / "evals" / "nextyear.json").read_text())
    return {c["fact"] for c in chks if c.get("fact")}
