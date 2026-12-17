"""
Where do staff give up? This file is yours to change.

recipes.py calls analyse() on last month's usage logs and checks what it returns.

TODO: the logs aren't as clean as they look. Ask Swathi what's in them before you trust a
    single number: python3 recipes.py 21 call
"""
import csv
from collections import Counter, defaultdict
from datetime import datetime

SCREENS = ["home", "login", "aisle", "scan", "qty", "done"]


def _shift(hour):
    if 6 <= hour < 14:
        return "morning"
    if 14 <= hour < 22:
        return "evening"
    return "night"


def analyse(events_csv, stores_csv):
    """Returns:
    {"sessions": int, "completed": int, "completion_rate": float (0 to 1),
     "funnel": {screen: sessions that reached it},
     "stuck_at": the screen most unfinished sessions ended on,
     "completion_by_shift": {"morning": float, "evening": float, "night": float},
     "taps_per_report": mean screens per completed session, to 1 decimal,
     "worst_store": store_id with the lowest completion rate (20+ sessions)}"""
    with open(events_csv, newline="") as f:
        rows = list(csv.DictReader(f))

    sessions = defaultdict(list)
    for r in rows:
        sessions[r["session_id"]].append(r)

    funnel = {s: 0 for s in SCREENS}
    last = Counter()
    shift_total, shift_done = Counter(), Counter()
    store_total, store_done = Counter(), Counter()
    taps = []
    for evs in sessions.values():
        evs.sort(key=lambda r: r["ts_utc"])
        screens = [e["screen"] for e in evs]
        for s in set(screens):
            funnel[s] += 1
        done = "done" in screens
        hour = datetime.strptime(evs[0]["ts_utc"], "%Y-%m-%dT%H:%M:%SZ").hour
        shift = _shift(hour)
        shift_total[shift] += 1
        store_total[evs[0]["store_id"]] += 1
        if done:
            shift_done[shift] += 1
            store_done[evs[0]["store_id"]] += 1
            taps.append(len(evs))
        else:
            last[screens[-1]] += 1

    completed = sum(1 for evs in sessions.values() if any(e["screen"] == "done" for e in evs))
    worst = min((s for s in store_total if store_total[s] >= 20), key=lambda s: store_done[s] / store_total[s])
    return {
        "sessions": len(sessions),
        "completed": completed,
        "completion_rate": completed / len(sessions),
        "funnel": funnel,
        "stuck_at": last.most_common(1)[0][0],
        "completion_by_shift": {k: shift_done[k] / shift_total[k] for k in ("morning", "evening", "night")},
        "taps_per_report": round(sum(taps) / len(taps), 1),
        "worst_store": int(worst),
    }
