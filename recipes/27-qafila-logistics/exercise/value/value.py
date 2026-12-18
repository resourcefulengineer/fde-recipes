"""
What the routing tool saved Qafila. Turki's team wrote this for the QBR deck.

    python3 exercise/value/value.py

compute() takes two lists of rows from the weekly ops export (csv.DictReader rows, all
strings) and returns the figures. Finance hasn't accepted it.
"""
import csv
import json
import sys
from pathlib import Path

DRIVER_SAR_PER_HOUR = 38


def _cost(rows):
    return sum(float(r["fuel_sar"]) + float(r["driver_hours"]) * DRIVER_SAR_PER_HOUR for r in rows)


def compute(before_rows, after_rows):
    deliveries_before = sum(int(r["deliveries"]) for r in before_rows)
    deliveries_after = sum(int(r["deliveries"]) for r in after_rows)
    cpd_before = _cost(before_rows) / deliveries_before
    cpd_after = _cost(after_rows) / deliveries_after
    saving = (cpd_before - cpd_after) * deliveries_after
    weeks = len({r["week_start"] for r in after_rows})
    return {
        "cost_per_delivery_before": round(cpd_before, 4),
        "cost_per_delivery_after": round(cpd_after, 4),
        "deliveries": deliveries_after,
        "saving_sar": round(saving, 2),
        "annual_saving_sar": round(saving * 52 / weeks, 2),
    }


def _read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    data = Path(__file__).resolve().parents[1] / "customer"
    if len(sys.argv) == 3:
        before, after = sys.argv[1], sys.argv[2]
    else:
        before, after = data / "ops_2025.csv", data / "ops_2026.csv"
    print(json.dumps(compute(_read(before), _read(after)), indent=2))
