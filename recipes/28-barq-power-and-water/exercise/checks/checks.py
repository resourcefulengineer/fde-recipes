"""
The checks behind recipe 28. recipes.py runs them; you don't run this file.

The harness runs your slice exactly the way Shamsa will:

    python3 exercise/slice/run.py --readings readings.csv --accounts accounts.csv --out <folder>

then reads <folder>/visits.csv. It checks three things: it runs end to end, it answers the
one agreed question correctly, and it doesn't build anything else.

Your own checks go in mine.json: one meter's readings and the answer you expect.

    {"id": "M01", "why": "a meter that wraps at 99,999 is not tampering",
     "status": "active", "readings": {"2026-11-28": "99990,5", "2026-11-29": "8,1", "2026-11-30": "25,0"},
     "expect": "none"}

"expect" is "tamper", "not reporting", "stuck" or "none". Add "today": "2026-11-30" when the
case needs a date with no reading for this meter (another meter reports that day).
"""
import csv
import datetime as dt
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
CUSTOMER = HERE.parent / "customer"
EXTRAS = r"dashboard|forecast|billing|sap\b|predict|model"
MAX_LINES = 100


def _readings(path):
    out = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            days = out.setdefault(r["meter_id"], {})
            if r["register_kwh"].strip():
                days[dt.date.fromisoformat(r["reading_date"])] = float(r["register_kwh"].replace(",", "."))
    return out


def _accounts(path):
    with open(path, newline="", encoding="utf-8") as f:
        return {r["meter_id"]: r for r in csv.DictReader(f)}


def truth(rpath, apath):
    """What Shamsa's crews should get, and which trap each meter is."""
    reads, accts = _readings(rpath), _accounts(apath)
    today = max(d for days in reads.values() for d in days)
    want, kind = {}, {}
    for m, days in reads.items():
        status = accts[m]["status"]
        ds = sorted(days)
        drops = [(days[a], days[b]) for a, b in zip(ds, ds[1:]) if days[b] < days[a]]
        rolled = [p for p in drops if p[0] > 98999 and p[1] < 1000]
        recent = any(today - dt.timedelta(days=i) in days for i in range(3))
        window = [today - dt.timedelta(days=i) for i in range(8)]
        flat = all(d in window and d in days for d in window) and len({days[d] for d in window}) == 1
        all_days = {today - dt.timedelta(days=i) for i in range((today - min(ds)).days + 1)}
        holes = all_days - set(days)
        uses = [days[b] - days[a] for a, b in zip(ds, ds[1:]) if days[b] >= days[a]]
        if len(drops) > len(rolled):
            want[m], kind[m] = "tamper", "tamper"
        elif not recent:
            want[m], kind[m] = "not reporting", "dead"
        elif status in ("vacant", "disconnected"):
            kind[m] = "vacant"
        elif flat:
            want[m], kind[m] = "stuck", "stuck"
        elif rolled:
            kind[m] = "rollover"
        elif holes:
            kind[m] = "gap"
        elif uses and sum(uses) / len(uses) < 0.5:
            kind[m] = "low"
        else:
            trail = 0
            for a, b in reversed(list(zip(ds, ds[1:]))):
                if days[b] != days[a]:
                    break
                trail += 1
            kind[m] = "nearly" if trail >= 3 else "normal"
    return want, kind, {m: accts[m]["zone"] for m in accts}


def run_slice(slice_dir, rpath, apath):
    """Run it like Shamsa would. Returns (rows or None, files written, error)."""
    with tempfile.TemporaryDirectory(prefix="barq-") as tmp:
        return _run_in(slice_dir, rpath, apath, Path(tmp))


def _run_in(slice_dir, rpath, apath, out):
    try:
        p = subprocess.run([sys.executable, str(slice_dir / "run.py"), "--readings", str(rpath),
                            "--accounts", str(apath), "--out", str(out)],
                           capture_output=True, text=True, timeout=30, cwd=str(slice_dir))
    except subprocess.TimeoutExpired:
        return None, [], "took over 30 seconds"
    files = sorted(str(f.relative_to(out)) for f in out.rglob("*") if f.is_file())
    if p.returncode != 0:
        last = (p.stderr.strip().splitlines() or ["no error output"])[-1]
        return None, files, f"exited with {p.returncode}: {last}"
    if not (out / "visits.csv").exists():
        return None, files, "ran, but wrote no visits.csv"
    with open(out / "visits.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    return rows, files, ""


GROUPS = [
    ("tamper", "tamper found", "backwards", True, "a register going backwards is someone opening the meter"),
    ("dead", "not reporting found", "not-reporting", True, "no reading for three days is a dead comms unit"),
    ("stuck", "stuck meters found", "stuck", True, "seven days of no use in an occupied flat is a stuck meter"),
    ("rollover", "rollover isn't tamper", "rollover", False, "old registers wrap at 99,999. That's not tampering"),
    ("gap", "a blank isn't a zero", "gaps", False, "a blank is a missed reading, not zero use and not a drop"),
    ("vacant", "vacant flats skipped", "vacant", False, "vacant or disconnected: no use is normal"),
    ("low", "decimal commas read", "export-format", False, "23992,6 is 23992.6. Drop the decimals and a light user looks stuck"),
    ("nearly", "seven days, not fewer", "stuck", False, "a few flat days isn't stuck. Shamsa said seven"),
    ("normal", "normal meters left alone", "register", False, "flagged a meter with ordinary daily use"),
]


def evaluate(slice_dir, mode=None, mine=()):
    if mode == "nextweek":
        rpath, apath = HERE / "nextweek_readings.csv", HERE / "nextweek_accounts.csv"
    else:
        rpath, apath = CUSTOMER / "readings.csv", CUSTOMER / "accounts.csv"
    want, kind, zones = truth(rpath, apath)
    res = []

    def add(cid, label, ok, why):
        res.append({"id": cid, "label": label, "ok": bool(ok), "why": "" if ok else why})

    rows, files, err = run_slice(slice_dir, rpath, apath)
    add("RUN", "runs end to end", rows is not None, err)
    extra = [f for f in files if f != "visits.csv"]
    add("SCOPE", "only the agreed output", rows is not None and not extra,
        f"also wrote {', '.join(extra)}. Nobody agreed to those" if extra else "no visits.csv to check")
    src = (slice_dir / "run.py").read_text(encoding="utf-8")
    imports = re.findall(rf"^\s*(?:from|import)\s+(\S*(?:{EXTRAS})\S*)", src, re.M | re.I)
    add("SCOPE", "nothing else built", not imports, f"run.py still pulls in {', '.join(sorted(set(imports)))}")
    code = [l for l in src.splitlines() if l.strip() and not l.strip().startswith("#")]
    add("SCOPE", "a thin slice", len(code) <= MAX_LINES,
        f"run.py is {len(code)} lines of code. A slice for one question fits in {MAX_LINES}")

    got = {}
    if rows:
        head, body = rows[0], rows[1:]
        ok_head = [h.strip().lower() for h in head] == ["meter_id", "zone", "reason"]
        keys = [(r[1], r[0]) for r in body if len(r) >= 3]
        add("OUT", "zone, meter, reason", ok_head and keys == sorted(keys),
            "Shamsa's crews work by zone: columns meter_id, zone, reason, sorted by zone"
            if not ok_head else "not sorted by zone, then meter")
        for r in body:
            if len(r) >= 3:
                got[r[0].strip()] = r[2].strip().lower()
    else:
        add("OUT", "zone, meter, reason", False, "no output to check")

    for k, label, fact, should, why in GROUPS:
        meters = sorted(m for m in kind if kind[m] == k)
        if should:
            bad = [m for m in meters if got.get(m) != want[m]]
            detail = ", ".join(f"{m} ({got[m]})" if m in got else f"{m} missing" for m in bad)
        else:
            bad = [m for m in meters if m in got]
            detail = ", ".join(f"{m} flagged {got[m]}" for m in bad)
        add({"rollover": "WRAP"}.get(k, k.upper()), label, rows is not None and not bad, f"{why}: {detail}" if bad else "no output to check")

    for m in mine:
        res.append(_mine(slice_dir, m))
    return res


def _mine(slice_dir, case):
    with tempfile.TemporaryDirectory(prefix="barq-mine-") as t:
        return _mine_in(slice_dir, case, Path(t))


def _mine_in(slice_dir, case, tmp):
    rp, ap = tmp / "r.csv", tmp / "a.csv"
    lines = ["meter_id;reading_date;register_kwh"] + [f"RK-TEST;{d};{v}" for d, v in sorted(case["readings"].items())]
    accts = f"meter_id,zone,status\nRK-TEST,Test,{case.get('status', 'active')}\n"
    if case.get("today"):
        lines.append(f"RK-CLOCK;{case['today']};1000,0")
        accts += "RK-CLOCK,Test,active\n"
    rp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    ap.write_text(accts, encoding="utf-8")
    rows, _, err = run_slice(slice_dir, rp, ap)
    if rows is None:
        return {"id": case["id"], "label": "mine", "ok": False, "why": err}
    got = next((r[2].strip().lower() for r in rows[1:] if len(r) >= 3 and r[0] == "RK-TEST"), "none")
    ok = got == case["expect"]
    return {"id": case["id"], "label": "mine", "ok": ok,
            "why": "" if ok else f"{case.get('why', '')} (expected {case['expect']}, got {got})"}


FACTS = {g[2] for g in GROUPS} | {"the-question", "output-format"}
