"""
How a forecast is scored. recipes.py runs this; you don't run this file.

The truth is what customers would have bought with full shelves. The data is simulated,
so we know it. A check is a few lines of JSON:

    {"id": "M01", "series": "MHQ|PASTRY", "check": "new_store"}

"check" is the label the eval groups by: steady, small_lift, ramadan_shift, stockouts,
stock_up_week, new_store, or your own word. Your checks run in the default eval. Add
"mode": "nextyear" to run one in --nextyear instead (Ramadan 2027, with Isa Town).

Every check except stock_up_week compares the forecast to the truth week by week, over
the stock-up week and all of Ramadan, and passes if the weekly error (WAPE: total absolute
error over total demand) is 12% or less. stock_up_week compares the seven days before
Ramadan as one total, within 15%: that's the order the buyers place.
"""
WEEKLY_LIMIT = 0.12
STOCK_UP_LIMIT = 0.15


def _weeks(days):
    return [days[i:i + 7] for i in range(0, len(days), 7)]


def run_check(chk, fc, truth):
    s = chk["series"]
    if s not in truth:
        return False, f"no truth for {s}"
    want = truth[s]
    got = fc.get(s)
    if not got:
        return False, f"no forecast for {s}"
    days = sorted(want)
    if chk["check"] == "stock_up_week":
        pre = days[:7]
        t = sum(want[d] for d in pre)
        f = sum(float(got.get(d, 0)) for d in pre)
        err = abs(f - t) / t
        return err <= STOCK_UP_LIMIT, f"{s}: week before Ramadan: forecast {f:.0f}, demand {t:.0f} ({(f - t) / t:+.0%})"
    abs_err = tot = 0.0
    for wk in _weeks(days):
        t = sum(want[d] for d in wk)
        f = sum(float(got.get(d, 0)) for d in wk)
        abs_err += abs(f - t)
        tot += t
    total_f = sum(float(got.get(d, 0)) for d in days)
    total_t = sum(want[d] for d in days)
    wape = abs_err / tot
    return wape <= WEEKLY_LIMIT, f"{s}: weekly error {wape:.0%}, total {(total_f - total_t) / total_t:+.0%} vs demand"


def label(chk):
    return chk["check"]
