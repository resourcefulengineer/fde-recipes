"""
Our version. Read it after you've had a go, not before.

Seven decisions, each from something said on the call.
"""
from datetime import datetime

# Lakshmi: anything over two hours is a screen left open at the end of a shift. Leave it out
# of the average, and say how many.
OUTLIER_SEC = 2 * 60 * 60
REPEAT_WINDOW_SEC = 7 * 24 * 60 * 60


def baseline(rows):
    # Lakshmi: the export runs twice on some days. A row is one leg of one call.
    legs = {}
    for r in rows:
        legs[(r["call_id"], int(r["leg"]))] = r

    # Lakshmi: a transfer is one call with several legs, all with the same call_id. It
    # belongs to the queue it came in on.
    calls = {}
    for (cid, leg), r in sorted(legs.items()):
        calls.setdefault(cid, []).append(r)

    handled, abandoned = [], 0
    for cid, parts in calls.items():
        first = parts[0]
        # Lakshmi: no agent and no talk time means they hung up in the queue.
        if not any(p["agent"] for p in parts):
            abandoned += 1
            continue
        # Asif: hold is not in talk time, and after-call work is in neither. All three are
        # the agent's time.
        total = sum(int(p["talk_sec"]) + int(p["hold_sec"]) + int(p["acw_sec"]) for p in parts)
        handled.append({"account": first["account"].strip(), "queue": first["queue"],
                        "start": datetime.fromisoformat(first["start"]), "total": total})

    normal = [c for c in handled if c["total"] <= OUTLIER_SEC]

    # Asif: rush a call and they ring back. A baseline without repeats lets an AI "cut"
    # handling time by pushing people to call twice.
    by_acct = {}
    for c in handled:
        by_acct.setdefault(c["account"], []).append(c["start"])
    repeats = sum(1 for c in handled
                  if any(0 < (s - c["start"]).total_seconds() <= REPEAT_WINDOW_SEC for s in by_acct[c["account"]]))

    by_queue = {}
    for c in normal:
        by_queue.setdefault(c["queue"], []).append(c["total"])
    return {
        "calls": len(handled),
        "aht_seconds": round(sum(c["total"] for c in normal) / len(normal), 1) if normal else 0.0,
        "abandoned": abandoned,
        "outliers": len(handled) - len(normal),
        "repeat_rate": round(repeats / len(handled), 3) if handled else 0.0,
        "by_queue": {q: round(sum(v) / len(v), 1) for q, v in sorted(by_queue.items())},
    }
