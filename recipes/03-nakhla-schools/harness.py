"""
How recipe 03 is run and scored. The runner (recipes.py) calls evaluate(), tested_facts()
and chat(). You don't need to read this to do the recipe.
"""
import importlib
import importlib.util
import json
import re
import sys
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("january",)

checks = fde_lib.load("nakhla_checks", EX / "evals" / "checks.py")

# The agent folder is a package (loop.py imports brain.py). Load it under a name of its own
# so it can't collide with another recipe's "agent".
_spec = importlib.util.spec_from_file_location("nakhla_agent", EX / "agent" / "__init__.py",
                                               submodule_search_locations=[str(EX / "agent")])
sys.modules["nakhla_agent"] = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sys.modules["nakhla_agent"])
loop = importlib.import_module("nakhla_agent.loop")


def _agent(solution):
    where = HERE / "solution" if solution else EX / "agent"
    retrieve = fde_lib.load("nakhla_solution_retrieve" if solution else "nakhla_your_retrieve", where / "retrieve.py")
    prompt = (where / "prompt.md").read_text()
    return lambda msg, campus=None: loop.answer(retrieve, prompt, msg, campus)


def _questions(mode, solution, include_mine):
    if mode == "january":
        return json.loads((EX / "evals" / "january.json").read_text())
    qs = json.loads((EX / "evals" / "questions.json").read_text())
    if include_mine:
        qs += json.loads(((HERE / "solution" if solution else EX / "evals") / "mine.json").read_text())
    return qs


def evaluate(solution=False, mode=None, include_mine=True):
    answer = _agent(solution)
    results = []
    for t in _questions(mode, solution, include_mine):
        try:
            reply = answer(t["msg"], t.get("campus"))
        except Exception as exc:  # noqa: BLE001
            ok, why = False, f"agent crashed: {type(exc).__name__}: {exc}"
        else:
            ok, why = checks.run(t, reply)
        results.append({"id": t["id"], "label": checks.label(t), "ok": ok, "why": why})
    return results


def tested_facts():
    qs = json.loads((EX / "evals" / "questions.json").read_text())
    qs += json.loads((EX / "evals" / "january.json").read_text())
    return {t["fact"] for t in qs if t.get("fact")}


def chat(solution=False, mode=None):
    answer = _agent(solution)
    B, D, O = fde_lib.BOLD, fde_lib.DIM, fde_lib.OFF
    print(f"\n{B}Nakhla Schools admissions assistant{O}  {D}(ctrl-c to quit){O}")
    for hint in ("Dubai: What is the sibling discount?",
                 "When does my son need to turn 4 by?",
                 "Sharjah: Is Huda Saleh ahead of my son?"):
        print(f"{D}try: {hint}{O}")
    print(f"{D}To ask from a campus page, start with the campus and a colon.{O}\n")
    page = re.compile(r"^\s*(Dubai|Sharjah|Abu Dhabi)\s*:\s*(.+)$", re.I)
    try:
        while True:
            msg = input(f"{B}parent{O} ").strip()
            if not msg:
                continue
            m = page.match(msg)
            campus, text = (m.group(1).title(), m.group(2)) if m else (None, msg)
            print(f"{B}agent{O}  {answer(text, campus)}\n")
    except (KeyboardInterrupt, EOFError):
        print()
