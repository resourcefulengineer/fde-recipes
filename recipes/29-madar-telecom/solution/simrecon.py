"""
SIM reconciliation: SIMs active on the network but not billed, and billed but not active.

    python simrecon.py --billing billing.csv --network network.csv --date 2026-12-01 --out reports

Writes reports/recon_YYYYMMDD.csv. Finance's macro reads that file by column position:
don't change its format. See README.md.
"""
import argparse
import csv
import datetime
import os
import re

# Settings, all in one place.
LAG_HOURS = 48  # new SIMs take up to two days to reach billing
DEFAULT_OUT = os.environ.get("RECON_OUT", "reports")


def msisdn(raw):
    # billing writes 96550001234, 0096550001234 or 50001234; network writes +965 5000 1234
    s = re.sub(r"[^0-9]", "", raw or "")
    if s.startswith("00"):
        s = s[2:]
    return "965" + s if len(s) == 8 else s


def load(path):
    """Rows keyed by number. Last row wins. Handles the BOM Excel adds and blank lines."""
    rows = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            r = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
            number = msisdn(r.get("msisdn"))
            if any(r.values()) and number:
                r["msisdn"] = number
                rows[number] = r
    return rows


def billed(r):
    return r.get("billing_status", "").upper() == "BILLING"


def active(r):
    return r.get("status", "").upper() == "ACTIVE"


def too_new(r, report_date):
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            ts = datetime.datetime.strptime(r.get("activated_at", ""), fmt)
        except ValueError:
            continue
        return ts > report_date - datetime.timedelta(hours=LAG_HOURS)
    return False


def reconcile(billing, network, report_date):
    out = []
    for number, n in network.items():
        b = billing.get(number)
        if active(n) and not (b and billed(b)) and not too_new(n, report_date):
            out.append([number, "ACTIVE_NOT_BILLED", (b or {}).get("plan", ""), n.get("status", "").upper(),
                        n.get("activated_at", "")])
    for number, b in billing.items():
        n = network.get(number)
        if billed(b) and not (n and active(n)):
            out.append([number, "BILLED_NOT_ACTIVE", b.get("plan", ""),
                        (n or {}).get("status", "MISSING").upper() or "MISSING", (n or {}).get("activated_at", "")])
    return sorted(out, key=lambda x: (x[1], x[0]))


def main():
    ap = argparse.ArgumentParser(description="SIM reconciliation")
    ap.add_argument("--billing", required=True)
    ap.add_argument("--network", required=True)
    ap.add_argument("--date", required=True, help="report date, YYYY-MM-DD")
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args()

    report_date = datetime.datetime.strptime(args.date, "%Y-%m-%d")
    rows = reconcile(load(args.billing), load(args.network), report_date)
    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, "recon_%s.csv" % report_date.strftime("%Y%m%d"))
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["msisdn", "issue", "plan", "network_status", "activated"])
        w.writerows(rows)
        w.writerow(["TOTAL", str(len(rows)), "", "", ""])
    print("%d issues written to %s" % (len(rows), path))


if __name__ == "__main__":
    main()
