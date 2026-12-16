"""
Our version. Line Ramadan up by its own calendar, not last year's dates. Learn how much
each product lifts on each day of Ramadan, from days the shelves weren't empty. Then
apply that to where each store is now, so a store with no Ramadan history still gets one.
"""
import datetime as dt
from collections import defaultdict
from statistics import mean

PRE_DAYS = 7          # the stock-up week before the first day
LEVEL_DAYS = 56       # how far back "where the store is now" looks
BASE_GAP = (60, 15)   # a past year's normal level: 60 to 15 days before its stock-up week


def _d(s):
    return dt.date.fromisoformat(s)


def _windows(ramadan):
    """{year: (first day of the stock-up week, last day of Ramadan, first day of Ramadan)}"""
    return {r["year"]: (_d(r["first_day"]) - dt.timedelta(days=PRE_DAYS), _d(r["last_day"]), _d(r["first_day"]))
            for r in ramadan}


def _ramadan_day(d, wins):
    """Days from the first day of Ramadan (-7 to -1 is the stock-up week), or None."""
    for lo, hi, first in wins.values():
        if lo <= d <= hi:
            return (d - first).days
    return None


def forecast(sales, stock, ramadan, start, end):
    wins = _windows(ramadan)
    empty = {(r["date"], r["store"], r["sku"]) for r in stock if r["closing_stock"] == 0}
    hist = defaultdict(dict)   # series -> {date: units}, only days the shelf didn't run out
    for r in sales:
        if (r["date"], r["store"], r["sku"]) not in empty:
            hist[r["store"] + "|" + r["sku"]][_d(r["date"])] = r["units_sold"]
    last = max(_d(r["date"]) for r in sales)

    def normal(s, lo, hi):
        return {d: u for d, u in hist[s].items() if lo <= d <= hi and _ramadan_day(d, wins) is None}

    # weekday pattern per series, from its last year of normal days
    dow = {}
    for s in hist:
        days = normal(s, last - dt.timedelta(days=364), last)
        avg = mean(days.values())
        dow[s] = {w: mean([u for d, u in days.items() if d.weekday() == w] or [avg]) / avg for w in range(7)}

    def level(s, lo, hi):
        days = normal(s, lo, hi)
        return mean(u / dow[s][d.weekday()] for d, u in days.items()) if len(days) >= 14 else None

    # lift by ramadan day, per product, pooled over stores and past years
    ratios = defaultdict(list)
    for year, (lo, hi, first) in wins.items():
        if hi > last:
            continue
        for s in hist:
            base = level(s, lo - dt.timedelta(days=BASE_GAP[0]), lo - dt.timedelta(days=BASE_GAP[1]))
            if not base:
                continue
            sku = s.split("|")[1]
            for d, u in hist[s].items():
                if lo <= d <= hi:
                    ratios[(sku, (d - first).days)].append(u / (base * dow[s][d.weekday()]))
    lift = {k: mean(v) for k, v in ratios.items()}

    out = {}
    for s in hist:
        sku = s.split("|")[1]
        now = level(s, last - dt.timedelta(days=LEVEL_DAYS), last)
        out[s] = {}
        d, stop = _d(start), _d(end)
        while d <= stop:
            k = _ramadan_day(d, wins)
            m = 1.0
            if k is not None:
                # a 30-day Ramadan after 29-day ones: reuse the last day we have
                m = lift.get((sku, k)) or lift.get((sku, k - 1)) or 1.0
            out[s][d.isoformat()] = round(now * dow[s][d.weekday()] * m, 1)
            d += dt.timedelta(days=1)
    return out
