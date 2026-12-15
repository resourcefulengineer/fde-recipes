"""
How recipe 05 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.
"""
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("june",)

checks = fde_lib.load("r05_checks", EX / "evals" / "checks.py")


def _fixtures(solution, include_mine):
    cases = json.loads((EX / "evals" / "fixtures.json").read_text())
    if include_mine:
        cases += json.loads(((HERE / "solution" if solution else EX / "evals") / "mine.json").read_text())
    return cases


def evaluate(solution=False, mode=None, include_mine=True):
    path = HERE / "solution" / "forecast.py" if solution else EX / "forecast.py"
    mod = fde_lib.load("r05_solution_forecast" if solution else "r05_your_forecast", path)
    results = []
    try:
        rates = mod.no_show_rates(*checks.history())
        held = checks.heldout("june" if mode == "june" else "may", mod, rates)
    except Exception as exc:  # noqa: BLE001
        held = [{"id": "H00", "label": "held_out_weeks", "ok": False,
                 "why": f"crashed on the real history: {type(exc).__name__}: {exc}"}]
    if mode == "june":
        return [{k: v for k, v in x.items() if k != "fact"} for x in held]
    for c in _fixtures(solution, include_mine):
        try:
            ok, why = checks.run_fixture(c, mod)
        except Exception as exc:  # noqa: BLE001
            ok, why = False, f"crashed: {type(exc).__name__}: {exc}"
        results.append({"id": c["id"], "label": c.get("group", "fixture"), "ok": ok, "why": why})
    return results + [{k: v for k, v in x.items() if k != "fact"} for x in held]


def tested_facts():
    cases = json.loads((EX / "evals" / "fixtures.json").read_text())
    return {c["fact"] for c in cases if c.get("fact")} | {"no-shows", "weekend-nights", "agency", "swaps",
                                                         "not-no-shows", "ramadan"}
