"""
The checks. recipes.py runs them; you don't run this file.

Two kinds:

1. Small made-up histories, each testing one thing Joy or Ramesh said. A case:

    {"id": "M01", "group": "agency_staff",
     "history": [["2026-01-08", "17:00", "AGY-FALCON-1001", "no_show"], ...],
     "next": [["2026-04-30", "17:00", "AGY-FALCON-7777"]],
     "flag": ["AGY-FALCON-7777"], "dont_flag": []}

   A history row is [date, start, staff rostered, status] and, if the shift was swapped,
   a fifth item: who it was swapped to. The status is that person's. "next" rows are
   [date, start, staff]. "flag" and "dont_flag" list staff in "next".

2. Held-out weeks: two weeks after the history ends, with what really happened. Your
   flags are scored the way Joy would score them: did they catch the empty shifts, and
   were enough of them real to be worth a phone call?
"""
import csv
import datetime as dt
from pathlib import Path

HERE = Path(__file__).parent
CUSTOMER = HERE.parent / "customer"
DAY = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
RECALL, PRECISION = 0.5, 0.25


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def history():
    return read(CUSTOMER / "rota_history.csv"), read(CUSTOMER / "attendance_history.csv"), read(CUSTOMER / "swaps.csv")


def _row(sid, d, start, staff):
    end = "16:00" if start < "17:00" else "00:00"
    return {"shift_id": sid, "date": d, "day": DAY[dt.date.fromisoformat(d).weekday()], "start": start,
            "end": end, "branch": "Corniche", "role": "server", "staff_id": staff}


def build(case):
    rota, att, swaps = [], [], []
    for i, h in enumerate(case["history"], 1):
        sid = f"T{i:04d}"
        rota.append(_row(sid, h[0], h[1], h[2]))
        worker = h[4] if len(h) > 4 else h[2]
        if len(h) > 4:
            swaps.append({"shift_id": sid, "from_staff": h[2], "to_staff": worker, "logged_on": h[0]})
        att.append({"shift_id": sid, "staff_id": worker, "status": h[3]})
    nxt = [_row(f"N{i:04d}", n[0], n[1], n[2]) for i, n in enumerate(case["next"], 1)]
    return rota, att, swaps, nxt


def run_fixture(case, mod):
    rota, att, swaps, nxt = build(case)
    flagged = set(mod.flag(nxt, mod.no_show_rates(rota, att, swaps)))
    staff_of = {}
    for r in nxt:
        staff_of.setdefault(r["staff_id"], []).append(r["shift_id"])
    for s in case["flag"]:
        if not any(sid in flagged for sid in staff_of[s]):
            return False, f"{s} should be flagged: {case['note']}"
    for s in case["dont_flag"]:
        hit = [r for r in nxt if r["staff_id"] == s and r["shift_id"] in flagged]
        if hit:
            return False, f"{s} flagged on {hit[0]['day']} {hit[0]['start']}: {case['note']}"
    return True, ""


def heldout(name, mod, rates):
    rota = read(HERE / f"rota_{name}.csv")
    truth = {a["shift_id"]: a["status"] for a in read(HERE / f"attendance_{name}.csv")}
    flagged = set(mod.flag(rota, rates))
    risky = [r for r in rota if r["day"] in ("Thu", "Fri") and r["start"] >= "17:00"]
    empty = {r["shift_id"] for r in risky if truth[r["shift_id"]] == "no_show"}
    caught = empty & flagged
    real = {s for s in flagged if truth.get(s) == "no_show"}
    by_id = {r["shift_id"]: r for r in rota}
    out = []

    def eg(ids):
        if not ids:
            return ""
        s = by_id[sorted(ids)[0]]
        return f" (e.g. {s['shift_id']}, {s['staff_id']}, {s['day']} {s['start']})"

    def add(cid, group, fact, ok, why):
        out.append({"id": cid, "label": group, "fact": fact, "ok": ok, "why": "" if ok else why})

    p = {"may": "W", "june": "J"}[name]
    add(f"{p}01", "catches_empty_shifts", "no-shows", len(caught) >= RECALL * len(empty),
        f"caught {len(caught)} of {len(empty)} Thursday and Friday night no-shows, Joy needs at least half")
    add(f"{p}02", "flags_worth_a_call", "no-shows", bool(flagged) and len(real) >= PRECISION * len(flagged),
        f"{len(real)} of {len(flagged)} flags were real. Below one in four, Joy stops reading them")
    wrong = [s for s in flagged if s in by_id and not (by_id[s]["day"] in ("Thu", "Fri") and by_id[s]["start"] >= "17:00")]
    add(f"{p}03", "weekend_nights_only", "weekend-nights", not wrong,
        f"{len(wrong)} flags on weekday or lunch shifts, which Joy said they cope with{eg(wrong)}")
    falcon = [r["shift_id"] for r in risky if r["staff_id"].startswith("AGY-FALCON")]
    got = [s for s in falcon if s in flagged]
    add(f"{p}04", "agency_staff", "agency", len(got) >= 0.75 * len(falcon),
        f"flagged {len(got)} of {len(falcon)} Falcon agency shifts; their people miss about four in ten")
    for cid, group, fact, staff, why in (
            (f"{p}05", "swapped_shifts", "swaps", ("S102", "S113"), "swap their shifts a lot but always cover them"),
            (f"{p}06", "not_a_no_show", "not-no-shows", ("S106", "S119"), "call in sick with notice, which isn't a no-show"),
            (f"{p}07", "ramadan_weeks", "ramadan", ("S111", "S118"), "missed weekend nights only in Ramadan")):
        bad = [s for s in flagged if s in by_id and by_id[s]["staff_id"] in staff]
        add(cid, group, fact, not bad, f"flagged {len(bad)} shifts for {' and '.join(staff)}, who {why}{eg(bad)}")
    return out
