"""
How recipe 27 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.
"""
import json
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("nextyear",)

checks = fde_lib.load("r27_checks", EX / "checks" / "checks.py")


def evaluate(solution=False, mode=None, include_mine=True):
    path = HERE / "solution" / "value.py" if solution else EX / "value" / "value.py"
    value = fde_lib.load("r27_solution_value" if solution else "r27_your_value", path)
    mine = []
    if include_mine:
        mine = json.loads(((HERE / "solution") if solution else (EX / "value")).joinpath("mine.json").read_text())
    return checks.run(value.compute, mode, mine)


def tested_facts():
    return set(checks.FACTS)
