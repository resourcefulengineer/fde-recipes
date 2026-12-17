"""
Our version. Read it after you've had a go, not before.

Three things Swathi said about the logs, each one a filter before any counting.
"""
import csv
from collections import Counter, defaultdict
from datetime import datetime, timedelta

SCREENS = ["home", "login", "aisle", "scan", "qty", "done"]
TRAINING_STORES = {99}         # HQ's training tablet. Trainers always finish.
LOCAL = timedelta(hours=4)     # logs are UTC, shifts are Muscat time


def _shift(hour):
    if 6 <= hour < 14:
        return "morning"
    if 14 <= hour < 22:
        return "evening"
    return "night"


def _load(events_csv):
    seen, rows = set(), []
    with open(events_csv, newline="") as f:
        for r in csv.DictReader(f):
            # Slow wifi resends the same event. Same id, same event.
            if r["event_id"] in seen or int(r["store_id"]) in TRAINING_STORES:
                continue
            seen.add(r["event_id"])
            rows.append(r)
    return rows


def analyse(events_csv, stores_csv):
    sessions = defaultdict(list)
    for r in _load(events_csv):
        sessions[r["session_id"]].append(r)

    funnel = {s: 0 for s in SCREENS}
    last = Counter()
    shift_total, shift_done = Counter(), Counter()
    store_total, store_done = Counter(), Counter()
    taps = []
    for evs in sessions.values():
        evs.sort(key=lambda r: (r["ts_utc"], r["event_id"]))
        screens = [e["screen"] for e in evs]
        for s in set(screens):
            funnel[s] += 1
        done = "done" in screens
        local = datetime.strptime(evs[0]["ts_utc"], "%Y-%m-%dT%H:%M:%SZ") + LOCAL
        shift = _shift(local.hour)
        store = int(evs[0]["store_id"])
        shift_total[shift] += 1
        store_total[store] += 1
        if done:
            shift_done[shift] += 1
            store_done[store] += 1
            taps.append(len(evs))
        else:
            last[screens[-1]] += 1

    completed = len(taps)
    worst = min((s for s in store_total if store_total[s] >= 20), key=lambda s: store_done[s] / store_total[s])
    return {
        "sessions": len(sessions),
        "completed": completed,
        "completion_rate": completed / len(sessions),
        "funnel": funnel,
        "stuck_at": last.most_common(1)[0][0],
        "completion_by_shift": {k: shift_done[k] / shift_total[k] for k in ("morning", "evening", "night")},
        "taps_per_report": round(sum(taps) / len(taps), 1),
        "worst_store": worst,
        "unfinished_by_screen": dict(last.most_common()),
    }
