"""
How recipe 10 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.
"""
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("nextquarter",)

scoring = fde_lib.load("r10_scoring", EX / "evals" / "scoring.py")
RUNS = {None: ("customer/complaints_2026.json", "evals/labels_2026.json", "evals/checks.json"),
        "nextquarter": ("evals/complaints_2027q1.json", "evals/labels_2027q1.json", "evals/nextquarter.json")}


def _classifier(solution):
    path = HERE / "solution" / "classify.py" if solution else EX / "classifier" / "classify.py"
    return fde_lib.load("r10_solution" if solution else "r10_classify", path)


def evaluate(solution=False, mode=None, include_mine=True):
    cfile, lfile, kfile = RUNS[mode]
    complaints = json.loads((EX / cfile).read_text())
    truth = json.loads((EX / lfile).read_text())
    chks = json.loads((EX / kfile).read_text())
    if include_mine and mode is None:
        mine = (HERE / "solution" if solution else EX / "evals") / "mine.json"
        chks += json.loads(mine.read_text())
    clf = _classifier(solution)
    got, crash = {}, None
    try:
        for c in complaints:
            got[c["id"]] = clf.classify(dict(c))
    except Exception as exc:  # noqa: BLE001
        crash = f"classifier crashed on {c['id']}: {type(exc).__name__}: {exc}"
    results = []
    for chk in chks:
        ok, why = (False, crash) if crash else scoring.run_check(chk, complaints, truth, got)
        results.append({"id": chk["id"], "label": scoring.label(chk), "ok": ok, "why": why})
    return results


def tested_facts():
    chks = json.loads((EX / "evals" / "checks.json").read_text())
    chks += json.loads((EX / "evals" / "nextquarter.json").read_text())
    return {c["fact"] for c in chks if c.get("fact")}
