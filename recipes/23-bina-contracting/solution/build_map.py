"""
Our version. Read it after you've had a go, not before.

FIELDS is the call, written down. build_map is the three lists, reconciled the way Gareth
and Munira said they should be.
"""
import csv
import json
import re
import sys
from pathlib import Path

FIELDS = {
    # Gareth: "If it's not Active in the ERP, it's not a project." Retention means finished.
    "live_projects":   {"source": "finance_erp.csv", "owner": "Gareth", "refresh": "monthly"},
    # Gareth: every variation goes through him into the ERP.
    "contract_value":  {"source": "finance_erp.csv", "owner": "Gareth", "refresh": "monthly"},
    # Gareth: finance closes the month and exports on the 3rd. Mona's team owns invoicing.
    "invoiced":        {"source": "finance_erp.csv", "owner": "Mona", "refresh": "monthly"},
    # Munira: the consultant's certified figure counts. The site's runs ahead.
    "pct_complete":    {"source": "planning_schedule.csv", "owner": "Munira", "refresh": "monthly"},
    "forecast_finish": {"source": "planning_schedule.csv", "owner": "Munira", "refresh": "monthly"},
    # Munira: Waleed's site managers fill the tracker every Thursday. It's the only place for these.
    "site_manager":    {"source": "site_tracker.csv", "owner": "Waleed", "refresh": "weekly"},
    "manpower":        {"source": "site_tracker.csv", "owner": "Waleed", "refresh": "weekly"},
}
GAP = 10  # points between site and certified progress before anyone should ask why


def _read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _code(raw):
    """Site engineers type the job number however they like. Planning drops the BC-.
    Anything that's a four-digit BC number is that project; anything else isn't one."""
    m = re.fullmatch(r"\s*(?:bc[\s-]*)?(\d{4})\s*", raw, re.I)
    return f"BC-{m.group(1)}" if m else None


def build_map(data_dir):
    d = Path(data_dir)
    fin, plan, site = _read(d / "finance_erp.csv"), _read(d / "planning_schedule.csv"), _read(d / "site_tracker.csv")

    live = sorted(r["project_code"] for r in fin if r["status"].strip().lower() == "active")
    live_set = set(live)
    certified = {_code(r["proj_id"]): int(r["pct_complete_certified"]) for r in plan}
    site_pct = {}
    only_site = []
    for r in site:
        code = _code(r["Job No"])
        if code not in live_set:
            only_site.append(r["Job No"].strip())
            continue
        site_pct[code] = int(r["% done"].strip().rstrip("%"))

    disagrees = sorted(c for c in live if c in certified and c in site_pct and abs(site_pct[c] - certified[c]) > GAP)
    return {"fields": FIELDS, "live_projects": live, "only_on_site_tracker": sorted(only_site),
            "live_not_in_planning": sorted(c for c in live if c not in certified),
            "progress_disagrees": disagrees,
            "counts": {"finance": len(fin), "planning": len(plan), "site": len(site)}}


if __name__ == "__main__":
    data = Path(__file__).parents[1] / "exercise" / "customer" / "data"
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "ownership.json"
    out.write_text(json.dumps(build_map(data), indent=2) + "\n")
    print(f"wrote {out}")
