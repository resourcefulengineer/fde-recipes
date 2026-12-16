"""
How recipe 14 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.
"""
import csv
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("nextbatch",)
SHARE = 0.3  # Hana and Yousef read sixty pages a day; the engine does two hundred

mt = fde_lib.load("r14_mt", EX / "customer" / "mt.py")
checks = fde_lib.load("r14_checks", EX / "evals" / "checks.py")


def _pipeline(solution):
    where = HERE / "solution" if solution else EX / "pipeline"
    return fde_lib.load("r14_solution_pipeline" if solution else "r14_your_pipeline", where / "pipeline.py")


def _pages(mode, solution, include_mine):
    name = "nextbatch.json" if mode == "nextbatch" else "pages.json"
    pages = json.loads((EX / "customer" / name).read_text())
    if include_mine and mode is None:
        mine = (HERE / "solution" if solution else EX / "evals") / "mine.json"
        pages += json.loads(mine.read_text())
    return pages


def evaluate(solution=False, mode=None, include_mine=True):
    pipe = _pipeline(solution)
    pages = _pages(mode, solution, include_mine)
    glossary = list(csv.DictReader((EX / "customer" / "glossary.csv").open(encoding="utf-8")))
    budget = int(len(pages) * SHARE)
    results, out = [], {}
    try:
        got = pipe.translate_batch([dict(p) for p in pages], mt, glossary)
        out = {r["id"]: r for r in got}
        plan = list(pipe.plan_review(got, [dict(p) for p in pages], budget))
        crashed = None
    except Exception as exc:  # noqa: BLE001
        got, plan, crashed = [], [], f"crashed: {type(exc).__name__}: {exc}"
    for p in pages:
        if "case" not in p:
            continue
        if crashed:
            ok, why = False, crashed
        elif p["id"] not in out:
            ok, why = False, "no result for this page"
        else:
            ok, why = checks.PAGE_CHECKS[p["check"]](p, out[p["id"]])
        results.append({"id": p["case"], "label": p["check"], "ok": ok, "why": why})
    for c in json.loads((EX / "evals" / "cases.json").read_text()):
        if crashed:
            ok, why = False, crashed
        else:
            ok, why = checks.batch_check(c, pages, got, plan, budget)
        results.append({"id": c["id"] if mode is None else "N" + c["id"], "label": c["check"], "ok": ok, "why": why})
    return results


def tested_facts():
    facts = {c["fact"] for c in json.loads((EX / "evals" / "cases.json").read_text())}
    for name in ("pages.json", "nextbatch.json"):
        facts |= {p["fact"] for p in json.loads((EX / "customer" / name).read_text()) if p.get("fact")}
    return {f for f in facts if f}
