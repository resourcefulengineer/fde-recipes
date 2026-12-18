#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# SIM RECONCILIATION TOOL  v3.2
# Ibrahim, revenue assurance automation. Started 2021.
#
# Compares the billing export with the network (HLR) export and reports
# SIMs that are active but not billed, and billed but not active.
#
# Usage: python3 simrecon.py [--billing FILE] [--network FILE] [--date YYYY-MM-DD] [--out DIR]
#        extra: --ftp --excel --email --tickets --forecast
#
# TODO: clean this up before handover
# TODO: move config to a file
# TODO: unit tests
#
import argparse
import csv
import datetime
import ftplib
import json
import math
import os
import random
import re
import smtplib
import sys
import time
import urllib.request
from email.mime.text import MIMEText

VERSION = "3.2"
DEBUG = False

# --- settings ---
BASE = "/home/ibrahim/recon"
INPUT_DIR = BASE + "/input"
OUTPUT_DIR = os.environ.get("RECON_OUT", BASE + "/out")
LAG_HOURS = 48  # new SIMs take up to 2 days to reach billing

# ticketing (phase 2)
TICKETS_URL = "https://tickets.madar.internal/api/v2/issues"
TICKETS_TOKEN = "mdr_tkt_4f9a1c2e8b7d6a5f3e2c1b0a"

# email (phase 2)
SMTP_HOST = "mail.madar.internal"
SMTP_USER = "recon-bot"
SMTP_PASSWORD = "Madar@2023!"
EMAIL_TO = ["revenue.assurance@madar.internal"]

# ftp (old finance share, decommissioned?)
FTP_HOST = "10.20.0.15"
FTP_USER = "finance_drop"
FTP_DIR = "/incoming/recon"


def log(msg):
    if DEBUG or os.environ.get("RECON_DEBUG"):
        print("[%s] %s" % (time.strftime("%H:%M:%S"), msg))


class ReconConfig(object):
    """Config object for v4. Not used yet."""

    def __init__(self, path=None):
        self.path = path or os.path.join(BASE, "config.json")
        self.values = {}

    def load(self):
        if os.path.exists(self.path):
            with open(self.path) as f:
                self.values = json.load(f)
        return self.values

    def get(self, key, default=None):
        return self.values.get(key, default)


# --- numbers ---

def normalise_msisdn(raw):
    # billing writes 96550001234, sometimes 50001234
    s = re.sub(r"[^0-9]", "", raw or "")
    if s.startswith("00"):
        s = s[2:]
    if len(s) == 8:
        s = "965" + s
    return s


def clean_number(raw):
    # network writes +965 5000 1234
    s = re.sub(r"[^0-9]", "", raw or "")
    if s.startswith("00"):
        s = s[2:]
    if len(s) == 8:
        s = "965" + s
    return s


def fix_msisdn(raw):
    # old version, before the 8 digit fix
    s = raw.replace("+", "").replace(" ", "")
    return s


# --- loading ---

def load_billing(path):
    log("loading billing " + path)
    rows = {}
    f = open(path, "r", encoding="utf-8-sig", newline="")
    reader = csv.DictReader(f)
    for row in reader:
        if row is None:
            continue
        if not any((v or "").strip() for v in row.values()):
            continue
        r = {}
        for k in row:
            r[(k or "").strip().lower()] = (row[k] or "").strip()
        msisdn = normalise_msisdn(r.get("msisdn", ""))
        if not msisdn:
            continue
        r["msisdn"] = msisdn
        rows[msisdn] = r
    f.close()
    log("billing rows: %d" % len(rows))
    return rows


def load_network(path):
    log("loading network " + path)
    rows = {}
    f = open(path, "r", encoding="utf-8-sig", newline="")
    reader = csv.DictReader(f)
    for row in reader:
        if row is None:
            continue
        if not any((v or "").strip() for v in row.values()):
            continue
        r = {}
        for k in row:
            r[(k or "").strip().lower()] = (row[k] or "").strip()
        msisdn = clean_number(r.get("msisdn", ""))
        if not msisdn:
            continue
        r["msisdn"] = msisdn
        rows[msisdn] = r
    f.close()
    log("network rows: %d" % len(rows))
    return rows


def load_billing_old(path):
    # v1 loader, semicolon export. keep just in case
    rows = {}
    with open(path) as f:
        for line in f:
            parts = line.strip().split(";")
            if len(parts) < 4:
                continue
            rows[fix_msisdn(parts[1])] = {"msisdn": fix_msisdn(parts[1]), "plan": parts[2], "billing_status": parts[3]}
    return rows


# --- rules ---

def is_billed(r):
    return (r.get("billing_status") or "").strip().upper() == "BILLING"


def is_active(r):
    return (r.get("status") or "").strip().upper() == "ACTIVE"


def parse_ts(s):
    s = (s or "").strip()
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.datetime.strptime(s, fmt)
        except ValueError:
            pass
    return None


def too_new(r, report_date):
    ts = parse_ts(r.get("activated_at"))
    if ts is None:
        return False
    return ts > report_date - datetime.timedelta(hours=48)


def reconcile(billing, network, report_date):
    out = []
    for msisdn in network:
        n = network[msisdn]
        if not is_active(n):
            continue
        b = billing.get(msisdn)
        if b is not None and is_billed(b):
            continue
        if too_new(n, report_date):
            log("skipping new sim " + msisdn)
            continue
        out.append({"msisdn": msisdn, "issue": "ACTIVE_NOT_BILLED",
                    "plan": (b or {}).get("plan", ""), "network_status": n.get("status", "").upper(),
                    "activated": n.get("activated_at", "")})
    for msisdn in billing:
        b = billing[msisdn]
        if not is_billed(b):
            continue
        n = network.get(msisdn)
        if n is not None and is_active(n):
            continue
        out.append({"msisdn": msisdn, "issue": "BILLED_NOT_ACTIVE", "plan": b.get("plan", ""),
                    "network_status": (n or {}).get("status", "MISSING").upper() or "MISSING",
                    "activated": (n or {}).get("activated_at", "")})
    out.sort(key=lambda x: (x["issue"], x["msisdn"]))
    return out


def reconcile_v1(billing, network):
    # old version without the lag. DO NOT USE
    out = []
    for m in network:
        if m not in billing:
            out.append({"msisdn": m, "issue": "ACTIVE_NOT_BILLED"})
    return out


# --- output ---

def write_report(rows, path):
    f = open(path, "w", newline="", encoding="utf-8")
    w = csv.writer(f)
    w.writerow(["msisdn", "issue", "plan", "network_status", "activated"])
    for r in rows:
        w.writerow([r["msisdn"], r["issue"], r["plan"], r["network_status"], r["activated"]])
    w.writerow(["TOTAL", str(len(rows)), "", "", ""])
    f.close()


def write_report_json(rows, path):
    with open(path, "w") as f:
        json.dump(rows, f, indent=2)


def export_excel(rows, path):
    # SpreadsheetML so finance can open it without the macro. Never finished.
    xml = ['<?xml version="1.0"?>', '<Workbook xmlns="urn:schemas-microsoft-com:office:spreadsheet">',
           '<Worksheet ss:Name="recon"><Table>']
    for r in rows:
        xml.append("<Row>" + "".join('<Cell><Data ss:Type="String">%s</Data></Cell>' % r[k]
                                     for k in ("msisdn", "issue", "plan")) + "</Row>")
    xml.append("</Table></Worksheet></Workbook>")
    with open(path, "w") as f:
        f.write("\n".join(xml))


def upload_ftp(path):
    ftp = ftplib.FTP(FTP_HOST)
    ftp.login(FTP_USER, os.environ.get("FTP_PASS", "finance123"))
    ftp.cwd(FTP_DIR)
    with open(path, "rb") as f:
        ftp.storbinary("STOR " + os.path.basename(path), f)
    ftp.quit()


def send_email(rows, path):
    body = "SIM reconciliation: %d issues. Report: %s" % (len(rows), path)
    msg = MIMEText(body)
    msg["Subject"] = "SIM recon " + time.strftime("%Y-%m-%d")
    msg["From"] = SMTP_USER + "@madar.internal"
    msg["To"] = ", ".join(EMAIL_TO)
    s = smtplib.SMTP(SMTP_HOST, 587)
    s.starttls()
    s.login(SMTP_USER, SMTP_PASSWORD)
    s.sendmail(msg["From"], EMAIL_TO, msg.as_string())
    s.quit()


def create_tickets(rows):
    for r in rows:
        if r["issue"] != "ACTIVE_NOT_BILLED":
            continue
        data = json.dumps({"title": "Unbilled SIM " + r["msisdn"], "queue": "RA"}).encode()
        req = urllib.request.Request(TICKETS_URL, data=data, headers={
            "Authorization": "Bearer " + TICKETS_TOKEN, "Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=10)


def forecast_churn(billing):
    # experiment for the 2023 offsite
    random.seed(42)
    plans = {}
    for r in billing.values():
        plans[r.get("plan", "")] = plans.get(r.get("plan", ""), 0) + 1
    return {p: round(n * (1 - math.exp(-random.random())), 1) for p, n in plans.items()}


# --- main ---

def main():
    ap = argparse.ArgumentParser(description="SIM reconciliation v" + VERSION)
    ap.add_argument("--billing", default=os.path.join(INPUT_DIR, "billing.csv"))
    ap.add_argument("--network", default=os.path.join(INPUT_DIR, "network.csv"))
    ap.add_argument("--date", default=None, help="report date, YYYY-MM-DD (default today)")
    ap.add_argument("--out", default=OUTPUT_DIR)
    ap.add_argument("--ftp", action="store_true")
    ap.add_argument("--excel", action="store_true")
    ap.add_argument("--email", action="store_true")
    ap.add_argument("--tickets", action="store_true")
    ap.add_argument("--forecast", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.date:
        report_date = datetime.datetime.strptime(args.date, "%Y-%m-%d")
    else:
        report_date = datetime.datetime.combine(datetime.date.today(), datetime.time())

    lag = datetime.timedelta(hours=LAG_HOURS)
    log("lag is %s" % lag)

    billing = load_billing(args.billing)
    network = load_network(args.network)
    rows = reconcile(billing, network, report_date)

    out_dir = args.out or os.environ.get("RECON_OUT") or "/home/ibrahim/recon/out"
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    path = os.path.join(out_dir, "recon_%s.csv" % report_date.strftime("%Y%m%d"))
    write_report(rows, path)

    if args.json:
        write_report_json(rows, path.replace(".csv", ".json"))
    if args.excel:
        export_excel(rows, path.replace(".csv", ".xml"))
    if args.ftp:
        upload_ftp(path)
    if args.email:
        send_email(rows, path)
    if args.tickets:
        create_tickets(rows)
    if args.forecast:
        print(json.dumps(forecast_churn(billing), indent=2))

    print("%d issues written to %s" % (len(rows), path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
