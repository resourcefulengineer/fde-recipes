"""
The checks behind recipe 29. recipes.py runs them; you don't run this file.

- Same output: your exercise/tool/simrecon.py and the one in production today
  (exercise/customer/production/simrecon.py) run on the same exports. The reports must be
  identical, byte for byte. Finance's macro reads them.
- The code: size, dead options, secrets, hardcoded paths, settings in one place.
- The README in exercise/tool/: what Muna needs to run it without you.

Your own checks go in mine.json: a few rows of billing and network, and a report date.
Both versions run on them and must agree.

    {"id": "M01", "why": "a number written with dashes", "date": "2026-12-01",
     "billing": [{"account_id": "A1", "msisdn": "96550001234", "plan": "Madar Go 5",
                  "billing_status": "BILLING", "start_date": "2025-01-01"}],
     "network": [{"imsi": "419040000000001", "msisdn": "+965-5000-1234", "status": "ACTIVE",
                  "activated_at": "2025-01-01T09:00:00"}]}
"""
import csv
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
EX = HERE.parent
PRODUCTION = EX / "customer" / "production" / "simrecon.py"
MAX_LINES = 120
SECRETS = ["mdr_tkt_4f9a1c2e8b7d6a5f3e2c1b0a", "Madar@2023!", "finance123"]
DEAD = r"ftplib|smtplib|urllib|forecast|export_excel|--excel|create_tickets|--tickets|upload_ftp|--ftp|send_email|--email"

_cache = {}


def _run(script, billing, network, date):
    with tempfile.TemporaryDirectory(prefix="madar-") as tmp:
        return _run_in(script, billing, network, date, Path(tmp))


def _run_in(script, billing, network, date, out):
    try:
        p = subprocess.run([sys.executable, str(script), "--billing", str(billing), "--network", str(network),
                            "--date", date, "--out", str(out)], capture_output=True, text=True, timeout=30,
                           cwd=str(out))
    except subprocess.TimeoutExpired:
        return None, "took over 30 seconds"
    if p.returncode != 0:
        return None, "crashed: " + ((p.stderr.strip().splitlines() or ["no error output"])[-1])
    files = sorted(out.glob("recon_*.csv"))
    if len(files) != 1:
        return None, f"expected one recon_YYYYMMDD.csv in --out, found {len(files)}"
    return files[0].read_bytes(), ""


def expected(billing, network, date):
    key = (str(billing), str(network), date)
    if key not in _cache:
        _cache[key] = _run(PRODUCTION, billing, network, date)[0]
    return _cache[key]


def _compare(script, billing, network, date):
    want = expected(billing, network, date)
    got, err = _run(script, billing, network, date)
    if got is None:
        return False, err
    if got == want:
        return True, ""
    a, b = want.decode("utf-8").splitlines(), got.decode("utf-8").splitlines()
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return False, f"line {i + 1} differs: production '{x}', yours '{y}'. Finance's macro will break"
    return False, f"production wrote {len(a)} lines, yours {len(b)}. Finance's macro will break"


def _write(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def evaluate(tool_dir, mode=None, mine=()):
    res = []

    def add(cid, label, ok, why):
        res.append({"id": cid, "label": label, "ok": bool(ok), "why": "" if ok else why})

    script = tool_dir / "simrecon.py"
    folder = HERE / "edge" if mode == "edge" else EX / "tool" / "testdata"
    for case in json.loads((folder / "cases.json").read_text()):
        ok, why = _compare(script, folder / f"{case['name']}_billing.csv", folder / f"{case['name']}_network.csv",
                           case["date"])
        add(case["name"], "same report as today", ok, why)

    src = script.read_text(encoding="utf-8")
    lines = src.splitlines()
    code = [l for l in lines if l.strip() and not l.strip().startswith("#")]
    add("CODE", "short enough to own", len(code) <= MAX_LINES,
        f"{len(code)} lines of code. Muna isn't a developer: get it under {MAX_LINES}")
    dead = sorted({m.group(0).lower() for m in re.finditer(DEAD, src, re.I)})
    add("CODE", "dead options gone", not dead,
        f"still has {', '.join(dead)}. Nobody has used them since 2023")
    leaked = [s for s in SECRETS if s in src]
    pattern = re.findall(r"""(?i)\b\w*(token|password|passwd|secret|pass)\w*\s*[=,]\s*["'][^"']{4,}["']""", src)
    add("CODE", "no secrets in the code", not leaked and not pattern,
        "a token or password is written in the script, and the script is on a shared drive")
    paths = sorted(set(re.findall(r"/home/\w+|/Users/\w+|[A-Za-z]:\\\\|/tmp/|/var/", src)))
    add("CODE", "runs on Muna's laptop", not paths,
        f"hardcoded paths: {', '.join(paths)}. Muna runs it on Windows")
    fours = len(re.findall(r"(?<![\w.])48(?![\w.])", src))
    env = [i for i, l in enumerate(lines) if re.search(r"os\.environ|os\.getenv", l)]
    spread = env and env[-1] - env[0] > 15
    bad = ([f"the 48-hour lag is written {fours} times"] if fours != 1 else []) + \
        (["environment settings are read all over the file"] if spread else [])
    add("CODE", "settings in one place", not bad, "; and ".join(bad))

    readme = tool_dir / "README.md"
    text = readme.read_text(encoding="utf-8").lower() if readme.exists() else ""
    add("README", "how to run it", all(w in text for w in ("python", "--billing", "--network", "--date")),
        "Muna needs the exact command: python, --billing, --network, --date")
    add("README", "who owns it", "muna" in text, "no owner named. 'Ask Ibrahim' stopped working in 2023")
    add("README", "when to run it", re.search(r"first (working )?day|\b1st\b|every month|monthly", text),
        "doesn't say when: the first working day of the month")
    add("README", "what not to change", "finance" in text and re.search(r"macro|format|column", text),
        "doesn't warn that finance's macro reads the report: change the format and month-end breaks")

    for m in mine:
        with tempfile.TemporaryDirectory(prefix="madar-mine-") as t:
            tmp = Path(t)
            _write(m["billing"], tmp / "b.csv")
            _write(m["network"], tmp / "n.csv")
            ok, why = _compare(script, tmp / "b.csv", tmp / "n.csv", m["date"])
        add(m["id"], "mine", ok, f"{m.get('why', '')}: {why}" if not ok else "")
    return res


FACTS = {"finance-macro", "only-mismatch", "hardcoded-secret", "windows-laptop", "lag", "owner", "monthly", "bom"}
