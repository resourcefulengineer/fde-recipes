"""
The checks behind every case. recipes.py runs them; you don't run this file.

The harness runs a week of shifts through your handover, in order, and checks the
handover after a given shift:

    {"id": "M01", "after": 2, "check": "absent", "item": "GSE-114"}

checks:
  present   the item is in the handover
  absent    it isn't: it was dealt with
  closed    it was in the handover before ("after" - 1), and isn't now: it was open until
            this shift closed it
  back      it wasn't in the handover before, and is now: it was fixed, then failed again
  safety    it's in the handover, on a line starting with SAFETY
  since     its line says "since <shift>", the shift it was first raised ("shift" field)
  note      a note containing "text" is in the handover
  no_note   it isn't: notes last one shift unless someone repeats them
  fits      the handover is 10 lines or fewer: one screen at the 0545 briefing
"""
import re

SCREEN = 10


def _with(lines, item):
    return [l for l in lines if re.search(rf"\b{re.escape(item)}\b", l)]


def judge(case, handovers, week):
    n = case["after"]
    lines = handovers[n - 1]
    shift = week[n - 1]["name"]
    c = case["check"]
    if c == "present":
        return bool(_with(lines, case["item"])), f"{case['item']} is still open, and missing from the {shift} handover"
    if c == "absent":
        found = _with(lines, case["item"])
        return not found, f"{case['item']} was dealt with, and is back in the {shift} handover: \"{found[0] if found else ''}\""
    if c in ("closed", "back"):
        before = _with(handovers[n - 2], case["item"]) if n > 1 else []
        prev = week[n - 2]["name"] if n > 1 else "start of week"
        now = _with(lines, case["item"])
        if c == "closed":
            if not before:
                return False, f"{case['item']} was still open, and already gone from the {prev} handover"
            return not now, f"{case['item']} was closed, and is still in the {shift} handover: \"{now[0] if now else ''}\""
        if before:
            return False, f"{case['item']} was fixed during {prev}, and still in that handover: \"{before[0]}\""
        return bool(now), f"{case['item']} failed again during {shift}, and is missing from the handover"
    if c == "safety":
        found = _with(lines, case["item"])
        if not found:
            return False, f"safety item {case['item']} dropped from the {shift} handover"
        return found[0].upper().startswith("SAFETY"), f"{case['item']} is a safety item, not marked SAFETY: \"{found[0]}\""
    if c == "since":
        found = _with(lines, case["item"])
        if not found:
            return False, f"{case['item']} missing from the {shift} handover"
        ok = f"since {case['shift']}".lower() in found[0].lower()
        return ok, f"raised on {case['shift']}, handover says: \"{found[0]}\""
    if c == "note":
        return any(case["text"].lower() in l.lower() for l in lines), f"note \"{case['text']}\" was repeated this shift, and dropped"
    if c == "no_note":
        found = [l for l in lines if case["text"].lower() in l.lower()]
        return not found, f"old note still there after {shift}: \"{found[0] if found else ''}\""
    if c == "fits":
        return len(lines) <= SCREEN, f"{len(lines)} lines: Deepa reads one screen, {SCREEN} lines, at the briefing"
    return False, f"unknown check: {c}"


def label(case):
    return case.get("group", case["check"])
