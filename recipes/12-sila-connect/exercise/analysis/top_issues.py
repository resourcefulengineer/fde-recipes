"""
What do customers complain about? This is the file you change.

This is the analyst's script from 2019, the one behind the "top complaints" slide Majid
shows the board every quarter. Run `python3 recipes.py 12 eval` to see how it holds up.

analyse(tickets, today) returns:

    {"labels": {"T00001": "BILLING", ...},          # one issue per ticket, or "OTHER"
     "top": [["BILLING", 412], ["FIBRE", 300], ...]} # most complained about first

tickets: [{"id", "opened", "agent", "customer", "category", "description"}, ...]
         straight from exercise/customer/tickets.csv. "category" is whatever the agent typed.
today:   "2026-12-18"

The issues: BILLING, SLOW_SPEED, NO_SERVICE, ROUTER, INSTALL, ROAMING, CANCEL, DSL_LINE,
FIBRE, PORTING.
"""
import csv
from collections import Counter
from pathlib import Path

MAP_FILE = Path(__file__).parents[1] / "customer" / "category_map.csv"


def _load_map():
    with open(MAP_FILE, newline="") as f:
        return {r["category"]: r["issue"] for r in csv.DictReader(f)}


CATEGORY_MAP = _load_map()


def normalise(category, description):
    return CATEGORY_MAP.get(category.strip().lower(), "OTHER")


def analyse(tickets, today):
    labels = {t["id"]: normalise(t["category"], t["description"]) for t in tickets}
    counts = Counter(labels.values())
    return {"labels": labels, "top": [list(kv) for kv in counts.most_common(10)]}
