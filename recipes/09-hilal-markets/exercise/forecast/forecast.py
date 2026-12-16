"""
The Ramadan forecast. This is the file you change.

Priya's spreadsheet method, in code: take what we sold on the same weekday last year.
It's what the buying team has used for years. Run `python3 recipes.py 09 eval` to see how
it would have done for Ramadan 2026.

forecast() gets the history the planners had on the day they ordered, and returns daily
demand for every store and product, for every day from start to end:

    {"MNM|DATES": {"2026-02-11": 61.0, "2026-02-12": 58.5, ...}, ...}

sales:   [{"date": "2024-01-01", "store": "MNM", "sku": "DATES", "units_sold": 37}, ...]
stock:   [{"date": "2024-01-01", "store": "MNM", "sku": "DATES", "closing_stock": 212}, ...]
ramadan: [{"year": 2024, "first_day": "2024-03-11", "last_day": "2024-04-09"}, ...]
"""
import datetime as dt


def _days(start, end):
    d = dt.date.fromisoformat(start)
    while d <= dt.date.fromisoformat(end):
        yield d
        d += dt.timedelta(days=1)


def forecast(sales, stock, ramadan, start, end):
    sold = {(r["store"] + "|" + r["sku"], r["date"]): r["units_sold"] for r in sales}
    series = sorted({r["store"] + "|" + r["sku"] for r in sales})
    out = {}
    for s in series:
        out[s] = {}
        for d in _days(start, end):
            # same weekday, 52 weeks ago
            last_year = (d - dt.timedelta(days=364)).isoformat()
            out[s][d.isoformat()] = float(sold.get((s, last_year), 0))
    return out
