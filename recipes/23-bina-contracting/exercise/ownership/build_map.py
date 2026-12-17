"""
The data ownership map. This file is yours to change.

Abdulaziz said "just use our data". Before anything reads it, someone has to know, for each
field the assistant will show, which file is the truth, who keeps it right, and how often
it changes. And where the three project lists disagree.

recipes.py calls build_map() on the folder of exports and checks what it returns.
To write the map out for Abdulaziz:  python3 exercise/ownership/build_map.py

TODO 1: FIELDS. Every value here should come from someone on the call, not from a guess.
    Ask: python3 recipes.py 23 call
TODO 2: build_map. The three lists don't agree, and they don't even write project codes
    the same way.
"""
import csv
import json
import sys
from pathlib import Path

# source: one of finance_erp.csv, planning_schedule.csv, site_tracker.csv
# owner: one person, by first name
# refresh: daily, weekly or monthly
FIELDS = {
    "live_projects":   {"source": "site_tracker.csv", "owner": "IT", "refresh": "real-time"},
    "contract_value":  {"source": "finance_erp.csv", "owner": "Finance", "refresh": "real-time"},
    "invoiced":        {"source": "finance_erp.csv", "owner": "Finance", "refresh": "real-time"},
    "pct_complete":    {"source": "site_tracker.csv", "owner": "IT", "refresh": "real-time"},
    "forecast_finish": {"source": "planning_schedule.csv", "owner": "Planning team", "refresh": "real-time"},
    "site_manager":    {"source": "site_tracker.csv", "owner": "Site team", "refresh": "real-time"},
    "manpower":        {"source": "site_tracker.csv", "owner": "Site team", "refresh": "real-time"},
}


def _read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build_map(data_dir):
    """Returns {"fields": FIELDS,
                "live_projects": [project codes like "BC-2282", sorted],
                "only_on_site_tracker": [Job No values on the site tracker that aren't live projects],
                "live_not_in_planning": [live project codes missing from planning's schedule],
                "progress_disagrees": [live project codes where site % and planning % differ by more than 10 points],
                "counts": {"finance": rows, "planning": rows, "site": rows}}"""
    d = Path(data_dir)
    fin, plan, site = _read(d / "finance_erp.csv"), _read(d / "planning_schedule.csv"), _read(d / "site_tracker.csv")

    live = sorted(r["project_code"] for r in fin)
    plan_pct = {r["proj_id"]: int(r["pct_complete_certified"]) for r in plan}
    only_site = [r["Job No"] for r in site if r["Job No"] not in live]
    not_planned = [c for c in live if c not in plan_pct]
    disagrees = [r["Job No"] for r in site
                 if r["Job No"] in plan_pct and abs(int(r["% done"].rstrip("%")) - plan_pct[r["Job No"]]) > 10]
    return {"fields": FIELDS, "live_projects": live, "only_on_site_tracker": only_site,
            "live_not_in_planning": not_planned, "progress_disagrees": disagrees,
            "counts": {"finance": len(fin), "planning": len(plan), "site": len(site)}}


if __name__ == "__main__":
    data = Path(__file__).parents[1] / "customer" / "data"
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "ownership.json"
    out.write_text(json.dumps(build_map(data), indent=2) + "\n")
    print(f"wrote {out}")
