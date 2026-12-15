"""
Shift no-show flags for Sumac Kitchens. This file and evals/mine.json are what you change.

Every Sunday Joy builds next week's rota. If she knows which shifts are likely to go
empty, she can line up cover before Thursday night, not during it.

You get the history from customer/, each file read with csv.DictReader:

    rota_history.csv        shift_id, date, day, start, end, branch, role, staff_id
    attendance_history.csv  shift_id, staff_id, status
    swaps.csv               shift_id, from_staff, to_staff, logged_on

no_show_rates() learns from the history. flag() takes next week's rota (same columns as
rota_history.csv) and whatever no_show_rates() returned, and lists the shift_ids Joy
should line up cover for.
"""

THRESHOLD = 0.2


def no_show_rates(rota, attendance, swaps):
    status = {(a["shift_id"], a["staff_id"]): a["status"] for a in attendance}
    counts = {}
    for r in rota:
        n, missed = counts.get(r["staff_id"], (0, 0))
        s = status.get((r["shift_id"], r["staff_id"]), "no_show")
        counts[r["staff_id"]] = (n + 1, missed + (s != "present"))
    return {who: missed / n for who, (n, missed) in counts.items()}


def flag(next_rota, rates):
    return [r["shift_id"] for r in next_rota if rates.get(r["staff_id"], 0) >= THRESHOLD]
