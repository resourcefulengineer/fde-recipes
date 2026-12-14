"""
The engine behind every scripted customer call. A recipe's people.py holds the data
(who says what, and which question earns which fact) and ends with:

    answer, main = fde_call.make(globals())
"""
import json
import os
import random
import re
import sys
from pathlib import Path

COLOURS = ["\033[33m", "\033[36m", "\033[35m"]
DIM, BOLD, GREEN, RED, OFF = "\033[2m", "\033[1m", "\033[32m", "\033[31m", "\033[0m"
if not sys.stdout.isatty() or os.environ.get("NO_COLOR"):
    COLOURS, DIM, BOLD, GREEN, RED, OFF = ["", "", ""], "", "", "", "", ""


def has(text, *patterns):
    return any(re.search(p, text) for p in patterns)


def make(spec):
    """spec is people.py's globals: NUM, COMPANY, TAGLINE, OPENING, PEOPLE, TRAPS."""
    facts = {f["id"]: f for f in json.loads((Path(spec["__file__"]).parent / "facts.json").read_text())}
    people = spec["PEOPLE"]
    first = next(iter(people))
    colour = {k: COLOURS[i % len(COLOURS)] for i, k in enumerate(people)}

    def answer(who, question, misses):
        t = question.lower().strip()
        for reply, fids, test in people[who]["lines"]:
            if test(t):
                return reply, list(fids), 0
        misses += 1
        if people[who].get("nudge") and misses >= 3:
            return people[who]["nudge"], [], 0
        return random.choice(people[who]["busy"]), [], misses

    def reveal(found):
        print(f"\n{BOLD}You found {len(found & facts.keys())} of {len(facts)}.{OFF}\n")
        for f in facts.values():
            if f["id"] in found:
                print(f"  {GREEN}found {OFF}  {f['fact']}")
            else:
                print(f"  {RED}MISSED{OFF}  {f['fact']}")
                print(f"          {DIM}ask {people[f['who']]['name']}: \"{f['question']}\"{OFF}")
        print(f"\n{DIM}What the evals check comes from these facts. Next: python3 recipes.py {spec['NUM']} eval{OFF}")

    def say(who, text, aside=""):
        name = people[who]["name"].lower()
        print(f"{colour[who]}{name:<8}{OFF} {DIM + aside + OFF + ' ' if aside else ''}{text}\n")

    def main():
        print(f"\n{BOLD}{spec['COMPANY']}{OFF}  {DIM}\"{spec['TAGLINE']}\"{OFF}\n")
        say(first, spec["OPENING"])
        others = [k for k in people if k != first]
        switches = ", ".join(f"/{k} for {people[k]['name']} ({people[k]['role']})" for k in others)
        print(f"{DIM}You're talking to {people[first]['name']}, {people[first]['role']}. Type {switches}, "
              f"/{first} to come back, and /done to end the call. Ask plain, specific questions.{OFF}\n")
        who, misses, turns, found = first, 0, 0, set()
        while True:
            try:
                q = input(f"{BOLD}you{OFF}      ").strip()
            except (EOFError, KeyboardInterrupt):
                q = "/done"
            if not q:
                continue
            if q == "/done":
                return reveal(found)
            if q.startswith("/") and q[1:] in people:
                who, misses = q[1:], 0
                print(f"{DIM}You're talking to {people[who]['name']}.{OFF}\n")
                continue
            reply, fids, misses = answer(who, q, misses)
            found.update(fids)
            say(who, reply)
            turns += 1
            if turns in spec.get("TRAPS", {}):
                by, text = spec["TRAPS"][turns]
                say(by, text, "(interrupting)")

    return answer, main
