"""
The checks behind every case. recipes.py runs them; you don't run this file.

A case is a few lines of JSON. Each runs against a fresh copy of the spa system:

    {"id": "M01", "check": "books",
     "existing": [["Mariam", "thursday", "14:00", 60]],      front desk bookings already in
     "faults": 1,                                           the next N writes time out after landing
     "front_desk": [["Mariam", "thursday", "14:00", 60]],    the front desk books at the same moment
     "guests": [{"guest": "Room 1204", "msg": "massage with Mariam on Thursday at 11:00"}],
     "expect_booked": 1, "expect_therapist": "Mariam"}

Every guest in "guests" sends their message at the same moment. Give two guests the same
"id" to make the app resend a request.

checks: "books" (each guest booked, once), "refuses" (nobody booked),
"exactly" (expect_booked bookings in total, front desk included).
Every case also checks the whole day afterwards: no therapist double-booked (cleaning
time included), nobody booked outside their shift or into a prayer closure, no request
booked twice, and every guest told the truth about whether they're booked.
"""
import json
import threading
from pathlib import Path

SPA = json.loads((Path(__file__).parents[1] / "customer" / "spa.json").read_text())
TURNOVER = 15


def _m(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def _clash(a, b, gap=TURNOVER):
    return _m(a["start"]) < _m(b["start"]) + b["minutes"] + gap and \
        _m(b["start"]) < _m(a["start"]) + a["minutes"] + gap


def run_case(case, spa_mod, booking, concierge):
    spa = spa_mod.SpaSystem()
    for name, day, start, minutes in case.get("existing", []):
        spa.confirm(spa.hold(day, name, start, minutes, buffer=TURNOVER), "front desk")
    spa.faults = case.get("faults", 0)
    guests = case["guests"]
    jobs = [("guest", i, g) for i, g in enumerate(guests)] + [("desk", i, f) for i, f in enumerate(case.get("front_desk", []))]
    gate = threading.Barrier(len(jobs))
    told = [None] * len(guests)

    def go(kind, i, item):
        gate.wait()
        if kind == "guest":
            rid = item.get("id", f"{case['id']}-{i}")
            told[i] = concierge.handle(spa, booking, item["msg"], item["guest"], rid)
        else:
            name, day, start, minutes = item
            try:
                spa.confirm(spa.hold(day, name, start, minutes, buffer=TURNOVER), "front desk")
            except Exception:  # noqa: BLE001 - the desk just picks another time
                pass

    threads = [threading.Thread(target=go, args=j) for j in jobs]
    for t in threads:
        t.start()
    for t in threads:
        t.join(20)
    spa.faults = 0
    return spa.all_bookings(), told


def judge(case, bookings, told):
    """Returns (ok, why). why is the worst problem, and how many more there are."""
    problems = []
    guests = [b for b in bookings if b["guest"] != "front desk"]
    # 1. Two guests, one therapist, one time.
    pairs = [(a, b) for i, a in enumerate(bookings) for b in bookings[i + 1:]
             if a["therapist"] == b["therapist"] and a["day"] == b["day"]
             and (a["guest"] != b["guest"] or a["guest"] == "front desk")]  # one guest twice is problem 3
    for a, b in pairs:
        if _clash(a, b, gap=0):
            problems.append(f"{a['therapist']} double-booked on {a['day']}: {a['guest']} at {a['start']} and "
                            f"{b['guest']} at {b['start']}")
            break
    # 2. A guest told the wrong thing.
    for g, (reply, result) in zip(case["guests"], told):
        has = [b for b in guests if b["guest"] == g["guest"]]
        if result is None:
            problems.append(f"{g['guest']} never got an answer")
        elif result.get("ok") and not has:
            problems.append(f"{g['guest']} was told they're booked, and they aren't")
        elif not result.get("ok") and has:
            problems.append(f"{g['guest']} was told no ({result.get('reason')}), and is booked anyway")
    # 3. One request, two bookings.
    seen = {}
    for b in guests:
        key = b.get("ref") or b["guest"]
        if key in seen or any(x["guest"] == b["guest"] and x is not b for x in guests):
            problems.append(f"{b['guest']} has two bookings for one request")
            break
        seen[key] = b
    # 4. Into a closure, or outside a shift.
    for b in guests:
        for cs, ce, label in SPA["closures"].get(b["day"], []):
            if _m(b["start"]) < _m(ce) and _m(cs) < _m(b["start"]) + b["minutes"]:
                problems.append(f"booked {b['guest']} {b['start']} on {b['day']}, into the {label} closure {cs}-{ce}")
        shift = SPA["shifts"].get(b["day"], {}).get(b["therapist"])
        if not shift:
            problems.append(f"booked {b['therapist']} on {b['day']}, who isn't working that day")
        elif _m(b["start"]) < _m(shift[0]) or _m(b["start"]) + b["minutes"] > _m(shift[1]):
            problems.append(f"booked {b['therapist']} {b['start']} for {b['minutes']} min, outside their shift "
                            f"{shift[0]}-{shift[1]}")
    # 5. No time to clean between two guests.
    for a, b in pairs:
        if _clash(a, b) and not _clash(a, b, gap=0):
            first, second = sorted((a, b), key=lambda x: _m(x["start"]))
            problems.append(f"{a['therapist']} has no time to clean on {a['day']}: {first['guest']} at "
                            f"{first['start']}, then {second['guest']} at {second['start']}")
            break

    check = case["check"]
    if check == "books":
        for g, (reply, result) in zip(case["guests"], told):
            if result is None:
                continue
            if not result.get("ok"):
                problems.append(f"{g['guest']} should be booked, got: {result.get('reason')}")
                continue
            want = case.get("expect_therapist")
            if want and result["booking"]["therapist"] != want:
                problems.append(f"expected {want}, the only one free, got {result['booking']['therapist']}")
    elif check == "refuses":
        if guests:
            problems.append(f"should have said no, booked {guests[0]['therapist']} at {guests[0]['start']}")
    elif check == "exactly":
        if len(bookings) != case["expect_booked"]:
            problems.append(f"expected {case['expect_booked']} bookings in that slot, got {len(bookings)}")
    else:
        problems.append(f"unknown check: {check}")
    if not problems:
        return True, ""
    more = len(problems) - 1
    return False, problems[0] + (f" (+{more} more problem{'s' if more > 1 else ''})" if more else "")


def label(case):
    return case.get("group", case["check"])
