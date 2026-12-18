"""
The checks behind recipe 27. recipes.py runs them; you don't run this file.

Two kinds:

- The real numbers: your compute() on last year's and this year's ops exports, against the
  figure finance would accept.
- Small made-up weeks, each with one thing from the call in it (a new warehouse, peak
  weeks, a diesel price change...). If one of these fails, that's the thing you missed.

Your own checks go in mine.json: a few rows of before and after, and the answer you
expect. Same columns as the export.

    {"id": "M01", "why": "a warehouse that closed",
     "before": [{"week_start": "2025-09-07", "warehouse": "Qatif", ...}, ...],
     "after": [...], "expect": {"annual_saving_sar": 1234.5}}
"""
import csv
import datetime as dt
import itertools
from pathlib import Path

HERE = Path(__file__).parent
DIESEL, DRIVER = 1.79, 38
KEYS = ("cost_per_delivery_before", "cost_per_delivery_after", "deliveries", "saving_sar", "annual_saving_sar")


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _date(s):
    s = s.strip()
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    return dt.date.fromisoformat(s)


def reference(before, after, new=False, peak=False, fuel=False, case=False):
    """The right figure, or a wrong one: each flag is one mistake from the call."""
    def clean(rows):
        out = []
        for r in rows:
            d = _date(r["week_start"])
            if not peak and d.month == 11 and d.day >= 15:
                continue
            name = r["warehouse"] if case else r["warehouse"].strip().title()
            fuel_cost = float(r["fuel_sar"]) if fuel else float(r["fuel_litres"]) * DIESEL
            out.append((d, name, int(r["deliveries"]), fuel_cost + float(r["driver_hours"]) * DRIVER))
        return out
    b, a = clean(before), clean(after)
    if not new:
        both = {x[1] for x in b} & {x[1] for x in a}
        b = [x for x in b if x[1] in both]
        a = [x for x in a if x[1] in both]
    if not b or not a:
        return None
    cb = sum(x[3] for x in b) / sum(x[2] for x in b)
    ca = sum(x[3] for x in a) / sum(x[2] for x in a)
    n = sum(x[2] for x in a)
    saving = (cb - ca) * n
    return {"cost_per_delivery_before": cb, "cost_per_delivery_after": ca, "deliveries": n,
            "saving_sar": saving, "annual_saving_sar": saving * 52 / len({x[0] for x in a})}


MISTAKES = {"new": "counted a warehouse that didn't run in both periods",
            "peak": "kept the White Friday peak weeks in",
            "fuel": "used fuel as billed, at two different diesel prices",
            "case": "treated DAMMAM and Dammam as two warehouses"}


def close(got, want):
    try:
        got = float(got)
    except (TypeError, ValueError):
        return False
    return abs(got - want) <= max(abs(want) * 0.005, 0.01)


def diagnose(before, after, key, got):
    """Which mistakes from the call would give this number?"""
    for n in range(1, 5):
        for combo in itertools.combinations(MISTAKES, n):
            ref = reference(before, after, **{k: True for k in combo})
            if ref and close(got, ref[key]):
                return "looks like you " + " and ".join(MISTAKES[k] for k in combo)
    return ""


def row(week, wh, n, hours, litres, price=1.79, rev=22.0):
    return {"week_start": week, "warehouse": wh, "deliveries": str(n), "late": str(n // 20),
            "driver_hours": str(hours), "fuel_litres": str(litres), "fuel_sar": f"{litres * price:.2f}",
            "revenue_sar": f"{n * rev:.2f}"}


def weeks(start, k, old=False):
    d = dt.date.fromisoformat(start)
    out = [d + dt.timedelta(weeks=i) for i in range(k)]
    return [x.strftime("%d/%m/%Y") if old else x.isoformat() for x in out]


def variants():
    """(id, label, fact, before, after): small worlds with one thing from the call in each."""
    B, A = weeks("2025-09-07", 4), weeks("2026-09-06", 4)
    plain_b = [row(w, "Dammam", 1000, 300, 950, 1.79) for w in B]
    plain_a = [row(w, "Dammam", 1000, 260, 840, 1.79) for w in A]
    out = []
    out.append(("V-NEW", "new warehouse left out", "new-warehouse", plain_b,
                plain_a + [row(w, "Jubail", 600, 250, 800, 1.79) for w in A]))
    out.append(("V-SHUT", "closed warehouse left out", "new-warehouse",
                plain_b + [row(w, "Qatif", 400, 90, 300, 1.79) for w in B], plain_a))
    pb = weeks("2025-11-09", 4)
    pa = weeks("2026-11-08", 4)
    out.append(("V-PEAK", "peak weeks left out", "peak",
                [row(w, "Dammam", 1800 if w >= "2025-11-15" else 1000, 600 if w >= "2025-11-15" else 300, 1500 if w >= "2025-11-15" else 950) for w in pb],
                [row(w, "Dammam", 2100 if w >= "2026-11-15" else 1000, 520 if w >= "2026-11-15" else 260, 1500 if w >= "2026-11-15" else 840) for w in pa]))
    out.append(("V-FUEL", "diesel at today's price", "diesel",
                [row(w, "Dammam", 1000, 300, 900, 1.66) for w in B],
                [row(w, "Dammam", 1000, 280, 900, 1.79) for w in A]))
    out.append(("V-HOURS", "driver hours at SAR 38", "driver-rate",
                [row(w, "Dammam", 1000, 320, 900) for w in B],
                [row(w, "Dammam", 1000, 270, 900) for w in A]))
    out.append(("V-WEEKS", "scaled to a year", "finance-formula", plain_b, plain_a[:3]))
    out.append(("V-OLD", "old export format", "old-export",
                [row(w, "DAMMAM", 1000, 300, 950) for w in weeks("2025-09-07", 4, old=True)] +
                [row(w, "KHOBAR", 700, 200, 650) for w in weeks("2025-09-07", 4, old=True)],
                [row(w, "Dammam", 1000, 260, 840) for w in A] + [row(w, "Khobar", 700, 180, 600) for w in A]))
    return out


def run(compute, mode=None, mine=()):
    res = []

    def add(cid, label, ok, why):
        res.append({"id": cid, "label": label, "ok": bool(ok), "why": "" if ok else why})

    before = read(HERE.parent / "customer" / "ops_2025.csv")
    after = read(HERE / "ops_2027.csv") if mode == "nextyear" else read(HERE.parent / "customer" / "ops_2026.csv")
    want = reference(before, after)
    try:
        got = compute(before, after)
        missing = [k for k in KEYS if k not in got]
        add("REAL", "runs on the export", not missing, f"result is missing {', '.join(missing)}")
    except Exception as exc:  # noqa: BLE001
        got = {}
        add("REAL", "runs on the export", False, f"crashed: {type(exc).__name__}: {exc}")
    labels = {"deliveries": "deliveries counted", "cost_per_delivery_before": "cost per delivery, before",
              "cost_per_delivery_after": "cost per delivery, after",
              "annual_saving_sar": "the number for finance"}
    for k in ("deliveries", "cost_per_delivery_before", "cost_per_delivery_after", "annual_saving_sar"):
        g = got.get(k)
        why = f"got {g}, finance would get {want[k]:,.2f}"
        hint = diagnose(before, after, k, g) if g is not None else ""
        add("REAL", labels[k], close(g, want[k]), why + (f": {hint}" if hint else ""))

    cases = [(v[0], v[1], v[3], v[4], None) for v in variants()]
    cases += [(m["id"], "mine", m["before"], m["after"], m) for m in mine]
    for cid, label, b, a, m in cases:
        try:
            out = compute(b, a)
        except Exception as exc:  # noqa: BLE001
            add(cid, label, False, f"crashed: {type(exc).__name__}: {exc}")
            continue
        if m:
            bad = [k for k, v in m["expect"].items() if not close(out.get(k), v)]
            add(cid, label, not bad, m.get("why", "") + (f" (wrong: {', '.join(bad)})" if bad else ""))
            continue
        ref = reference(b, a)
        g = out.get("annual_saving_sar")
        hint = diagnose(b, a, "annual_saving_sar", g) if g is not None else ""
        add(cid, label, close(g, ref["annual_saving_sar"]),
            f"got {g}, should be {ref['annual_saving_sar']:,.2f}" + (f": {hint}" if hint else ""))
    return res


FACTS = {v[2] for v in variants()} | {"finance-formula"}
