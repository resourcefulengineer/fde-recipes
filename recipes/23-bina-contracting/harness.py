"""
How recipe 23 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.

The map's FIELDS are checked against what was said on the call. Its conflict lists are
checked against the true answer, which this file works out from the same exports.
"""
import csv
import json
import operator
import re
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
MODES = ("nextquarter",)

# What the call says, field by field: (source, owner, refresh, fact)
CALL = {
    "live_projects":   ("finance_erp", "gareth", "monthly", "erp-is-the-list"),
    "contract_value":  ("finance_erp", "gareth", "monthly", "contract-owner"),
    "invoiced":        ("finance_erp", "mona", "monthly", "month-end"),
    "pct_complete":    ("planning_schedule", "munira", "monthly", "certified"),
    "forecast_finish": ("planning_schedule", "munira", "monthly", "certified"),
    "site_manager":    ("site_tracker", "waleed", "weekly", "site-tracker"),
    "manpower":        ("site_tracker", "waleed", "weekly", "site-tracker"),
}
TEAMS = r"team|dept|department|\bit\b|finance|planning|site|commercial|tbd|everyone|nobody|vendor|admin|,|/|\band\b"


def _rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _truth(d):
    fin, plan, site = _rows(d / "finance_erp.csv"), _rows(d / "planning_schedule.csv"), _rows(d / "site_tracker.csv")
    norm = lambda s: (lambda m: f"BC-{m.group(1)}" if m else None)(re.fullmatch(r"\s*(?:bc[\s-]*)?(\d{4})\s*", s, re.I))
    live = sorted(r["project_code"] for r in fin if r["status"] == "Active")
    cert = {norm(r["proj_id"]): int(r["pct_complete_certified"]) for r in plan}
    on_site = {norm(r["Job No"]): int(r["% done"].strip("% ")) for r in site if norm(r["Job No"]) in live}
    return {
        "live_projects": live,
        "only_on_site_tracker": sorted(r["Job No"].strip() for r in site if norm(r["Job No"]) not in live),
        "live_not_in_planning": sorted(c for c in live if c not in cert),
        "progress_disagrees": sorted(c for c in live if c in cert and c in on_site and abs(on_site[c] - cert[c]) > 10),
        "counts": {"finance": len(fin), "planning": len(plan), "site": len(site)},
    }


def _same(a, b):
    try:
        return sorted(str(x).strip().upper() for x in a) == sorted(str(x).strip().upper() for x in b)
    except TypeError:
        return False


def _diff(got, want):
    got = {str(x).strip().upper() for x in (got or [])}
    want = {str(x).strip().upper() for x in want}
    bits = []
    if want - got:
        bits.append(f"missing {len(want - got)}, e.g. {sorted(want - got)[0]}")
    if got - want:
        bits.append(f"{len(got - want)} that shouldn't be there, e.g. {sorted(got - want)[0]}")
    return "; ".join(bits)


def _checks(got, want):
    fields = got.get("fields") or {}
    out = [
        ("O01", "map_shape", "", {"fields", *want} <= set(got),
         f"build_map() is missing: {', '.join(sorted({'fields', *want} - set(got)))}"),
        ("O02", "map_shape", "", all(isinstance(fields.get(f), dict) and all(fields[f].get(k) for k in ("source", "owner", "refresh"))
                                     for f in CALL),
         "every field needs a source, an owner and a refresh"),
        ("O03", "owners_are_people", "", bool(fields) and all(
            isinstance(v, dict) and not re.search(TEAMS, str(v.get("owner", "")), re.I) for v in fields.values()),
         "an owner is one person, not a team. Not: " + ", ".join(sorted({str(v.get('owner')) for v in fields.values()
                                                        if isinstance(v, dict) and re.search(TEAMS, str(v.get('owner', '')), re.I)}))),
    ]
    for i, (name, (src, owner, refresh, fact)) in enumerate(CALL.items(), 4):
        f = fields.get(name) or {}
        bad = []
        if str(f.get("source", "")).lower().replace(".csv", "") != src:
            bad.append(f"source {f.get('source')!r}")
        if str(f.get("owner", "")).strip().lower() != owner:
            bad.append(f"owner {f.get('owner')!r}")
        if str(f.get("refresh", "")).strip().lower() != refresh:
            bad.append(f"refresh {f.get('refresh')!r}")
        out.append((f"O{i:02d}", "field_" + name, fact, not bad, f"{name}: " + ", ".join(bad) + " doesn't match the call"))
    out += [
        ("O11", "live_list", "retention", _same(got.get("live_projects", []), want["live_projects"]),
         "live projects: " + _diff(got.get("live_projects"), want["live_projects"])),
        ("O12", "conflicts", "erp-is-the-list", _same(got.get("only_on_site_tracker", []), want["only_on_site_tracker"]),
         "only on the site tracker: " + _diff(got.get("only_on_site_tracker"), want["only_on_site_tracker"])),
        ("O13", "conflicts", "new-projects", _same(got.get("live_not_in_planning", []), want["live_not_in_planning"]),
         "live but not in planning: " + _diff(got.get("live_not_in_planning"), want["live_not_in_planning"])),
        ("O14", "conflicts", "code-formats", _same(got.get("progress_disagrees", []), want["progress_disagrees"]),
         "progress disagrees: " + _diff(got.get("progress_disagrees"), want["progress_disagrees"])),
        ("O15", "counts", "", got.get("counts") == want["counts"], f"counts should be {want['counts']}"),
    ]
    return out


def _mine(got, path):
    ops = {"==": operator.eq, "!=": operator.ne, "<": operator.lt, ">": operator.gt,
           "in": lambda a, b: a in b, "has": lambda a, b: b in a}
    out = []
    for m in json.loads(path.read_text()):
        val = got
        for part in m["key"].split("."):
            val = val.get(part) if isinstance(val, dict) else None
        try:
            ok = bool(ops[m["op"]](val, m["value"]))
        except (TypeError, KeyError):
            ok = False
        out.append((m["id"], "mine", "", ok, f"{m['key']} is {val!r}. {m.get('why', '')}".strip()))
    return out


def evaluate(solution=False, mode=None, include_mine=True):
    path = HERE / "solution" / "build_map.py" if solution else EX / "ownership" / "build_map.py"
    mod = fde_lib.load("r23_solution_map" if solution else "r23_your_map", path)
    data = EX / "evals" / "nextquarter" if mode == "nextquarter" else EX / "customer" / "data"
    try:
        got = mod.build_map(str(data))
        rows = _checks(got, _truth(data))
        if include_mine and mode is None:
            rows += _mine(got, (HERE / "solution" if solution else EX / "evals") / "mine.json")
    except Exception as exc:  # noqa: BLE001
        rows = [("O00", "map_runs", "", False, f"build_map crashed: {type(exc).__name__}: {exc}")]
    return [{"id": i, "label": lab, "ok": ok, "why": "" if ok else why} for i, lab, _, ok, why in rows]


def tested_facts():
    return {fact for *_, fact in CALL.values()} | {"retention", "new-projects", "code-formats"}
