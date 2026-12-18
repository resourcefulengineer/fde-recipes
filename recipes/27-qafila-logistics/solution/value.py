"""
The number finance will sign: what the routing tool saved Qafila, like for like.

    python3 exercise/value/value.py

compute() takes two lists of rows from the weekly ops export (csv.DictReader rows, all
strings) and returns the figures. The rules are Victoria's, from the call.
"""
import csv
import datetime as dt
import json
import sys
from pathlib import Path

DIESEL_SAR_PER_LITRE = 1.79   # today's price, for both years, so fuel is like for like
DRIVER_SAR_PER_HOUR = 38      # fully loaded, finance's figure
WEEKS_A_YEAR = 52


def _date(s):
    s = s.strip()
    if "/" in s:  # the old TMS export, DD/MM/YYYY
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    return dt.date.fromisoformat(s)


def _peak(d):
    # White Friday season. Finance leaves these weeks out of every KPI.
    return d.month == 11 and d.day >= 15


def _clean(rows):
    out = []
    for r in rows:
        d = _date(r["week_start"])
        if _peak(d):
            continue
        out.append({"week": d, "warehouse": r["warehouse"].strip().title(),
                    "deliveries": int(r["deliveries"]), "hours": float(r["driver_hours"]),
                    "litres": float(r["fuel_litres"])})
    return out


def _cost_per_delivery(rows):
    cost = sum(r["litres"] for r in rows) * DIESEL_SAR_PER_LITRE + sum(r["hours"] for r in rows) * DRIVER_SAR_PER_HOUR
    return cost / sum(r["deliveries"] for r in rows)


def compute(before_rows, after_rows):
    before, after = _clean(before_rows), _clean(after_rows)
    # Like for like: only warehouses that ran in both periods.
    both = {r["warehouse"] for r in before} & {r["warehouse"] for r in after}
    before = [r for r in before if r["warehouse"] in both]
    after = [r for r in after if r["warehouse"] in both]
    cpd_before, cpd_after = _cost_per_delivery(before), _cost_per_delivery(after)
    deliveries = sum(r["deliveries"] for r in after)
    saving = (cpd_before - cpd_after) * deliveries
    weeks = len({r["week"] for r in after})
    return {
        "warehouses": sorted(both),
        "cost_per_delivery_before": round(cpd_before, 4),
        "cost_per_delivery_after": round(cpd_after, 4),
        "deliveries": deliveries,
        "saving_sar": round(saving, 2),
        "annual_saving_sar": round(saving * WEEKS_A_YEAR / weeks, 2),
    }


def _read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    here = Path(__file__).resolve().parents[1]
    data = here / "customer" if (here / "customer").exists() else here / "exercise" / "customer"
    if len(sys.argv) == 3:
        before, after = sys.argv[1], sys.argv[2]
    else:
        before, after = data / "ops_2025.csv", data / "ops_2026.csv"
    print(json.dumps(compute(_read(before), _read(after)), indent=2))
