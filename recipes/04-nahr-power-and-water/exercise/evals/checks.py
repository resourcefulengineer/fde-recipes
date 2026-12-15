"""
The checks behind every case. recipes.py runs them; you don't run this file.

A case is a few lines of JSON. Either a handful of rows written out by hand:

    {"id": "M01", "group": "transfers",
     "rows": [["C1", 1, "1001", "billing", "A101", "2026-10-01 09:00:00", 180, 0, 30],
              ["C1", 2, "1001", "meters",  "A102", "2026-10-01 09:03:00", 240, 0, 60]],
     "expect": {"calls": 1, "aht_seconds": 510.0}}

or a whole export from customer/: {"file": "calls_october.csv", "expect": {...}}.

Row columns, in order: call_id, leg, account, queue, agent, start, talk_sec, hold_sec,
acw_sec. Only the keys in "expect" are checked.
"""
import csv
from pathlib import Path

CUSTOMER = Path(__file__).parents[1] / "customer"
COLS = ["call_id", "leg", "account", "queue", "agent", "start", "talk_sec", "hold_sec", "acw_sec"]
TOLERANCE = {"aht_seconds": 0.5, "repeat_rate": 0.005, "by_queue": 0.5}
MEANS = {
    "calls": "handled calls",
    "aht_seconds": "average handling time",
    "abandoned": "abandoned calls",
    "outliers": "calls left out of the average",
    "repeat_rate": "repeat rate",
    "by_queue": "handling time by queue",
}


def rows_for(case):
    if "file" in case:
        with open(CUSTOMER / case["file"], newline="") as f:
            return list(csv.DictReader(f))
    return [dict(zip(COLS, (str(v) for v in r))) for r in case["rows"]]


def _close(key, got, want):
    if isinstance(want, dict):
        if not isinstance(got, dict) or set(got) != set(want):
            return False
        return all(_close(key, got[k], want[k]) for k in want)
    try:
        return abs(float(got) - float(want)) <= TOLERANCE.get(key, 0)
    except (TypeError, ValueError):
        return False


def run_case(case, out):
    if not isinstance(out, dict):
        return False, "baseline must return a dict"
    wrong = [f"{MEANS.get(key, key)}: got {out.get(key)}, expected {want}"
             for key, want in case["expect"].items() if not _close(key, out.get(key), want)]
    return not wrong, "; ".join(wrong)
