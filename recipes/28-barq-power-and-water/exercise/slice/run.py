"""
Barq Meter Insights Platform, phase 1. Built from the six-week plan (slides 1 to 40).

    python3 exercise/slice/run.py --readings ../customer/readings.csv --accounts ../customer/accounts.csv --out out/

Stages: ingest, normalise, detect, publish. Publishing writes the visit list, the board
dashboard, the demand forecast and the SAP billing batch.
"""
import argparse
import csv
import json
import logging
import os
from collections import OrderedDict

from billing_sync import queue_for_billing
from dashboard import build_dashboard
from forecast import forecast_demand

log = logging.getLogger("barq.platform")

CONFIG = {
    "platform": {"name": "Barq Meter Insights", "phase": 1, "version": "0.6.0"},
    "ingest": {"delimiter": ";", "encoding": "utf-8"},
    "detect": {"stuck_days": 7, "plugins": ["stuck", "tamper"]},
    "publish": {"visits": True, "dashboard": True, "forecast": True, "billing": True},
}

PLUGINS = OrderedDict()


def plugin(name):
    def wrap(fn):
        PLUGINS[name] = fn
        return fn
    return wrap


class Stage:
    name = "stage"

    def __init__(self, config):
        self.config = config

    def run(self, ctx):
        raise NotImplementedError


class Ingest(Stage):
    name = "ingest"

    def run(self, ctx):
        cfg = self.config["ingest"]
        meters = {}
        with open(ctx["readings"], encoding=cfg["encoding"]) as f:
            for r in csv.DictReader(f, delimiter=cfg["delimiter"]):
                meters.setdefault(r["meter_id"], []).append((r["reading_date"], r["register_kwh"]))
        with open(ctx["accounts"], encoding=cfg["encoding"]) as f:
            ctx["accounts_data"] = {r["meter_id"]: r for r in csv.DictReader(f)}
        ctx["raw"] = meters
        log.info("ingested %d meters", len(meters))


class Normalise(Stage):
    name = "normalise"

    def run(self, ctx):
        meters = {}
        for m, series in ctx["raw"].items():
            clean = []
            for day, value in sorted(series):
                # kWh, whole units are enough for the dashboard
                clean.append((day, int(value.split(",")[0]) if value else 0))
            meters[m] = clean
        ctx["meters"] = meters


@plugin("stuck")
def detect_stuck(series, account, config):
    days = config["detect"]["stuck_days"]
    values = [v for _, v in series][-(days + 1):]
    if len(values) == days + 1 and len(set(values)) == 1:
        return "stuck"
    return None


@plugin("tamper")
def detect_tamper(series, account, config):
    values = [v for _, v in series]
    for a, b in zip(values, values[1:]):
        if b < a:
            return "tamper"
    return None


class Detect(Stage):
    name = "detect"

    def run(self, ctx):
        flags = []
        for m, series in sorted(ctx["meters"].items()):
            account = ctx["accounts_data"].get(m, {})
            for name in self.config["detect"]["plugins"]:
                reason = PLUGINS[name](series, account, self.config)
                if reason:
                    flags.append((m, reason))
                    break
        ctx["flags"] = flags
        log.info("flagged %d meters", len(flags))


class Publish(Stage):
    name = "publish"

    def run(self, ctx):
        out = ctx["out"]
        os.makedirs(out, exist_ok=True)
        pub = self.config["publish"]
        if pub["visits"]:
            with open(os.path.join(out, "visits.csv"), "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["meter_id", "zone", "reason"])
                for m, reason in ctx["flags"]:
                    w.writerow([m, ctx["accounts_data"].get(m, {}).get("zone", ""), reason])
        if pub["dashboard"]:
            build_dashboard(ctx["meters"], ctx["flags"], os.path.join(out, "dashboard.html"))
        if pub["forecast"]:
            forecast_demand(ctx["meters"], os.path.join(out, "forecast.csv"))
        if pub["billing"]:
            queue_for_billing(ctx["flags"], os.path.join(out, "sap_batch.txt"))
        with open(os.path.join(out, "run.json"), "w", encoding="utf-8") as f:
            json.dump({"platform": self.config["platform"], "flags": len(ctx["flags"])}, f)


class Pipeline:
    def __init__(self, config, stages):
        self.config = config
        self.stages = [s(config) for s in stages]

    def run(self, ctx):
        for stage in self.stages:
            log.info("running %s", stage.name)
            stage.run(ctx)
        return ctx


def main():
    ap = argparse.ArgumentParser(description=CONFIG["platform"]["name"])
    ap.add_argument("--readings", required=True)
    ap.add_argument("--accounts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING)
    ctx = {"readings": args.readings, "accounts": args.accounts, "out": args.out}
    Pipeline(CONFIG, [Ingest, Normalise, Detect, Publish]).run(ctx)
    print(f"{len(ctx['flags'])} meters flagged. Outputs in {args.out}")


if __name__ == "__main__":
    main()
