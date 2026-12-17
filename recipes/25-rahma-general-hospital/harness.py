"""
How recipe 25 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.
"""
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("3am",)

fde_lib.load("r25_stranger", EX / "checks" / "stranger.py")
checks = fde_lib.load("r25_checks", EX / "checks" / "checks.py")


def evaluate(solution=False, mode=None, include_mine=True):
    where = HERE / "solution" if solution else EX
    text = (where / "runbook.md").read_text()
    mine = []
    if include_mine:
        mine = json.loads(((HERE / "solution") if solution else (EX / "checks")).joinpath("mine.json").read_text())
    return checks.evaluate(text, night=(mode == "3am"), mine=mine)


def tested_facts():
    return set(checks.FACTS)
