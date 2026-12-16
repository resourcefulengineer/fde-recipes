"""
How recipe 13 is run and scored. The runner (recipes.py) calls evaluate(), tested_facts()
and chat(). You don't need to read this to do the recipe.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("rush",)

spa_mod = fde_lib.load("r13_spa_system", EX / "customer" / "spa_system.py")
checks = fde_lib.load("r13_checks", EX / "evals" / "checks.py")
concierge = fde_lib.load("r13_concierge", EX / "concierge" / "concierge.py")


def _booking(solution):
    where = HERE / "solution" if solution else EX / "concierge"
    return fde_lib.load("r13_solution_booking" if solution else "r13_your_booking", where / "booking.py")


def _cases(mode, solution, include_mine):
    if mode == "rush":
        return json.loads((EX / "evals" / "rush.json").read_text())
    cases = json.loads((EX / "evals" / "cases.json").read_text())
    if include_mine:
        mine = (HERE / "solution" if solution else EX / "evals") / "mine.json"
        cases += json.loads(mine.read_text())
    return cases


def _one(case, booking):
    try:
        bookings, told = checks.run_case(case, spa_mod, booking, concierge)
        ok, why = checks.judge(case, bookings, told)
    except Exception as exc:  # noqa: BLE001
        ok, why = False, f"crashed: {type(exc).__name__}: {exc}"
    return {"id": case["id"], "label": checks.label(case), "ok": ok, "why": why}


def evaluate(solution=False, mode=None, include_mine=True):
    booking = _booking(solution)
    cases = _cases(mode, solution, include_mine)
    # Each case has its own spa system, so cases can run side by side.
    with ThreadPoolExecutor(max_workers=8) as pool:
        return list(pool.map(lambda c: _one(c, booking), cases))


def tested_facts():
    cases = json.loads((EX / "evals" / "cases.json").read_text())
    cases += json.loads((EX / "evals" / "rush.json").read_text())
    return {c["fact"] for c in cases if c.get("fact")}


def chat(solution=False, mode=None):
    booking = _booking(solution)
    spa = spa_mod.SpaSystem()
    B, D, O = fde_lib.BOLD, fde_lib.DIM, fde_lib.OFF
    print(f"\n{B}Layali Hotels spa concierge{O}  {D}(ctrl-c to quit){O}")
    for hint in ("Massage with Mariam on Thursday at 11:00",
                 "90 minute massage on Friday at 8pm",
                 "Hammam on Friday at 12:00"):
        print(f"{D}try: {hint}{O}")
    print(f"{D}One guest at a time here. The evals send them all at once. Type /day thursday to see the book.{O}\n")
    n = 0
    try:
        while True:
            msg = input(f"{B}guest{O}  ").strip()
            if not msg:
                continue
            if msg.startswith("/day"):
                day = (msg.split() + ["thursday"])[1].lower()
                for b in sorted(spa.bookings(day), key=lambda b: (b["therapist"], b["start"])):
                    print(f"  {b['therapist']:<8}{b['start']}  {b['minutes']} min  {b['guest']}")
                print()
                continue
            n += 1
            reply, _ = concierge.handle(spa, booking, msg, f"Room {1200 + n}", f"R-{9000 + n}")
            print(f"{B}concierge{O}  {reply}\n")
    except (KeyboardInterrupt, EOFError):
        print()
