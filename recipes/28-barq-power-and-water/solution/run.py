"""
Which meters should Shamsa's crews visit today? One question, one team, end to end.

    python3 run.py --readings readings.csv --accounts accounts.csv --out out/

Writes out/visits.csv: meter_id, zone, reason. Nothing else.
"""
import argparse
import csv
import datetime as dt
from pathlib import Path

ROLLOVER_TOP = 99999        # old registers wrap to zero after this
NOT_REPORTING_DAYS = 3      # no reading for this many days: dead comms unit
STUCK_DAYS = 7              # no use for this many days on an occupied account


def load_readings(path):
    """meter -> {date: register}. A blank or missing row means no reading, not zero."""
    out = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            day = dt.date.fromisoformat(r["reading_date"].strip())
            out.setdefault(r["meter_id"].strip(), {})
            raw = r["register_kwh"].strip()
            if raw:
                out[r["meter_id"].strip()][day] = float(raw.replace(",", "."))  # decimal commas
    return out


def load_accounts(path):
    with open(path, newline="", encoding="utf-8") as f:
        return {r["meter_id"].strip(): r for r in csv.DictReader(f)}


def is_rollover(prev, cur):
    return prev > ROLLOVER_TOP - 1000 and cur < 1000


def reason(days, today, status):
    dates = sorted(days)
    for a, b in zip(dates, dates[1:]):
        if days[b] < days[a] and not is_rollover(days[a], days[b]):
            return "tamper"
    recent = [today - dt.timedelta(days=i) for i in range(NOT_REPORTING_DAYS)]
    if not any(d in days for d in recent):
        return "not reporting"
    if status in ("vacant", "disconnected"):
        return None  # nobody there, so no use is normal
    window = [today - dt.timedelta(days=i) for i in range(STUCK_DAYS + 1)]
    if all(d in days for d in window) and len({days[d] for d in window}) == 1:
        return "stuck"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--readings", required=True)
    ap.add_argument("--accounts", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    readings, accounts = load_readings(args.readings), load_accounts(args.accounts)
    today = max(d for days in readings.values() for d in days)
    visits = []
    for meter, days in readings.items():
        acct = accounts.get(meter, {})
        why = reason(days, today, acct.get("status", "").strip().lower())
        if why:
            visits.append((acct.get("zone", "unknown").strip(), meter, why))

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "visits.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["meter_id", "zone", "reason"])
        for zone, meter, why in sorted(visits):
            w.writerow([meter, zone, why])
    print(f"{len(visits)} meters to visit on {today}, written to {out / 'visits.csv'}")


if __name__ == "__main__":
    main()
