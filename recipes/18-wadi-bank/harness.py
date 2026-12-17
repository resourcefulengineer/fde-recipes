"""
How recipe 18 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.
"""
import csv
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
CUST = EX / "customer"
MODES = ("nextweek",)

model = fde_lib.load("r18_qa_model", CUST / "qa_model.py")
checks = fde_lib.load("r18_checks", EX / "evals" / "checks.py")


def _read(p):
    return json.loads(p.read_text())


def _pipeline(solution):
    where = HERE / "solution" if solution else EX / "qa"
    return fde_lib.load("r18_solution_pipeline" if solution else "r18_your_pipeline", where / "pipeline.py")


def evaluate(solution=False, mode=None, include_mine=True):
    if mode == "nextweek":
        calls, cases = _read(CUST / "nextweek_calls.json"), _read(EX / "evals" / "nextweek.json")
    else:
        calls, cases = _read(CUST / "calls.json"), _read(EX / "evals" / "cases.json")
        if include_mine:
            cases += _read((HERE / "solution" if solution else EX / "evals") / "mine.json")
    by_id = {c["call_id"]: c for c in calls}
    glossary = list(csv.DictReader((CUST / "gulf_glossary.csv").open(encoding="utf-8")))
    pipe = _pipeline(solution)
    results = []
    for case in cases:
        # A case in mine.json can carry its own call instead of pointing at one.
        call = case["call"] if isinstance(case["call"], dict) else by_id.get(case["call"])
        try:
            if call is None:
                raise KeyError(f"no call {case['call']} in calls.json")
            ok, why = checks.judge(case, pipe.process(json.loads(json.dumps(call)), model.summarise, list(glossary)))
        except Exception as exc:  # noqa: BLE001
            ok, why = False, f"crashed: {type(exc).__name__}: {exc}"
        results.append({"id": case["id"], "lang": call["lang"] if call else "", "label": checks.label(case),
                        "ok": ok, "why": why})
    return results


def tested_facts():
    cases = _read(EX / "evals" / "cases.json") + _read(EX / "evals" / "nextweek.json")
    return {c["fact"] for c in cases if c.get("fact")}
