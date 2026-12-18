"""
How recipe 28 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.
"""
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("nextweek",)

checks = fde_lib.load("r28_checks", EX / "checks" / "checks.py")


def evaluate(solution=False, mode=None, include_mine=True):
    where = HERE / "solution" if solution else EX / "slice"
    mine = json.loads((where / "mine.json").read_text()) if include_mine else []
    return checks.evaluate(where, mode, mine)


def tested_facts():
    return set(checks.FACTS)
