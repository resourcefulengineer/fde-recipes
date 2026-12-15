"""
Our version. Read it after you've had a go, not before.

Six decisions, each from something said on the call.
"""
from datetime import date

THRESHOLD = 0.2
MIN_SHIFTS = 3  # fewer than this and a rate is a guess

# Joy: Ramadan weeks look nothing like the rest of the year. Shifts run iftar to 2am and
# half the team is fasting. Don't learn from them.
RAMADAN = (date(2026, 2, 18), date(2026, 3, 19))


def _risky(r):
    # Joy: weekdays we cope. Thursday and Friday nights we don't.
    return r["day"] in ("Thu", "Fri") and r["start"] >= "17:00"


def _who(staff_id):
    # Joy: agency staff are a different person every time. The agency is the one with a record.
    if staff_id.startswith("AGY-"):
        return "agency:" + staff_id.split("-")[1]
    return staff_id


def no_show_rates(rota, attendance, swaps):
    # Ramesh: cooks swap on WhatsApp and Joy types it in days later. The rota is the plan;
    # the swap says who was really meant to be there.
    swapped = {s["shift_id"]: s["to_staff"] for s in swaps}
    status = {(a["shift_id"], a["staff_id"]): a["status"] for a in attendance}
    counts = {}
    for r in rota:
        if not _risky(r) or RAMADAN[0] <= date.fromisoformat(r["date"]) <= RAMADAN[1]:
            continue
        staff = swapped.get(r["shift_id"], r["staff_id"])
        s = status.get((r["shift_id"], staff))
        if s is None:
            continue  # no record either way; don't count it against anyone
        n, missed = counts.get(_who(staff), (0, 0))
        # Joy: sick before noon is notice, and late is late. Only a no-show is a no-show.
        counts[_who(staff)] = (n + 1, missed + (s == "no_show"))
    return {who: missed / n for who, (n, missed) in counts.items() if n >= MIN_SHIFTS}


def flag(next_rota, rates):
    return [r["shift_id"] for r in next_rota if _risky(r) and rates.get(_who(r["staff_id"]), 0) >= THRESHOLD]
