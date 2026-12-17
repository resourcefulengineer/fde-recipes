"""
How recipe 26 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.
"""
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("yousef",)

checks = fde_lib.load("r26_checks", EX / "checks" / "checks.py")


def evaluate(solution=False, mode=None, include_mine=True):
    where = HERE / "solution" if solution else EX
    text = (where / "request.md").read_text()
    mine = []
    if include_mine:
        mine = json.loads(((HERE / "solution") if solution else (EX / "checks")).joinpath("mine.json").read_text())
    return checks.evaluate(text, yousef=(mode == "yousef"), mine=mine)


def tested_facts():
    return set(checks.FACTS)
