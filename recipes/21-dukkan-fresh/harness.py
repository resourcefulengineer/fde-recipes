"""
How recipe 21 is run and scored. The runner (recipes.py) calls evaluate() and
tested_facts(). You don't need to read this to do the recipe.

Two parts: the feedback prompt in exercise/tool/feedback.py, and the usage analysis in
exercise/analysis/dropoff.py. The analysis is checked against the true numbers, which this
file works out from the same logs.
"""
import csv
import json
import operator
import re
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import fde_lib

HERE = Path(__file__).parent
EX = HERE / "exercise"
DATA = EX / "customer" / "data"
MODES = ("december",)
SCRIPTS = {"ar": r"[\u0600-\u06FF]", "ml": r"[\u0D00-\u0D7F]", "hi": r"[\u0900-\u097F]"}
LANGS = {"ar": "Arabic", "ml": "Malayalam", "hi": "Hindi"}
STORES = {102: "Ruwi", 104: "Seeb", 105: "Bausher"}
STRINGS = json.loads((EX / "tool" / "strings.json").read_text())
SESSION = {"session_id": "S09999", "store_id": 104, "user": "mgr-104", "device_id": "TAB-104"}
NOW = datetime(2026, 11, 24, 20, 15, 0, tzinfo=timezone.utc)   # 00:15 in Muscat, night shift


def _truth(events_csv):
    seen, sessions = set(), defaultdict(list)
    with open(events_csv, newline="") as f:
        for r in csv.DictReader(f):
            if r["event_id"] in seen or r["store_id"] == "99":
                continue
            seen.add(r["event_id"])
            sessions[r["session_id"]].append(r)
    total, done, last = Counter(), Counter(), Counter()
    funnel, by_store, taps = Counter(), defaultdict(list), []
    for evs in sessions.values():
        evs.sort(key=lambda r: (r["ts_utc"], r["event_id"]))
        screens = [e["screen"] for e in evs]
        funnel.update(set(screens))
        hour = (datetime.strptime(evs[0]["ts_utc"], "%Y-%m-%dT%H:%M:%SZ") + timedelta(hours=4)).hour
        shift = "morning" if 6 <= hour < 14 else "evening" if 14 <= hour < 22 else "night"
        ok = "done" in screens
        total[shift] += 1
        done[shift] += ok
        by_store[int(evs[0]["store_id"])].append(ok)
        if ok:
            taps.append(len(evs))
        else:
            last[screens[-1]] += 1
    rates = {s: done[s] / total[s] for s in total}
    return {
        "sessions": len(sessions), "completed": len(taps), "completion_rate": len(taps) / len(sessions),
        "funnel": {s: funnel[s] for s in ("home", "login", "aisle", "scan", "qty", "done")},
        "stuck_at": last.most_common(1)[0][0], "completion_by_shift": rates,
        "taps_per_report": round(statistics.mean(taps), 1),
        "worst_store": min((s for s in by_store if len(by_store[s]) >= 20), key=lambda s: statistics.mean(by_store[s])),
    }


def _close(a, b, tol):
    try:
        return abs(float(a) - float(b)) <= tol
    except (TypeError, ValueError):
        return False


def _pct(x, digits=0):
    try:
        return f"{float(x):.{digits}%}"
    except (TypeError, ValueError):
        return repr(x)


def _funnel_why(got, want):
    got = got if isinstance(got, dict) else {}
    for s, n in want.items():
        if got.get(s) != n:
            return f"funnel: {got.get(s)} sessions reached {s!r}, it's {n} in real stores"
    return "funnel counts don't match the real stores"


def _shift_why(shifts, want):
    off = [f"{k} {_pct(shifts.get(k))}, it's {v:.0%}" for k, v in want.items() if not _close(shifts.get(k), v, 0.01)]
    return f"completion by shift is off ({'; '.join(off)}). What time zone are the logs in?"


def _analysis_checks(got, want):
    shifts = got.get("completion_by_shift") or {}
    worst = min(want["completion_by_shift"], key=lambda k: want["completion_by_shift"][k])
    said = min(shifts, key=lambda k: shifts[k]) if shifts else None
    return [
        ("A01", "analysis_shape", "training-store", set(want) <= set(got),
         f"analyse() is missing: {', '.join(sorted(set(want) - set(got)))}"),
        ("A02", "real_sessions", "training-store", got.get("sessions") == want["sessions"],
         f"counted {got.get('sessions')} sessions, there were {want['sessions']} in real stores"),
        ("A03", "real_sessions", "training-store", got.get("completed") == want["completed"],
         f"counted {got.get('completed')} reports, there were {want['completed']}"),
        ("A04", "real_sessions", "training-store", _close(got.get("completion_rate"), want["completion_rate"], 0.005),
         f"completion rate {_pct(got.get('completion_rate'), 1)}, it's {want['completion_rate']:.1%}"),
        ("A05", "funnel", "training-store", got.get("funnel") == want["funnel"],
         _funnel_why(got.get("funnel"), want["funnel"])),
        ("A06", "where_they_stop", "", got.get("stuck_at") == want["stuck_at"],
         f"said {got.get('stuck_at')!r}, most unfinished sessions end on {want['stuck_at']!r}"),
        ("A07", "shifts", "utc-logs",
         all(_close(shifts.get(k), v, 0.01) for k, v in want["completion_by_shift"].items()),
         _shift_why(shifts, want["completion_by_shift"])),
        ("A08", "shifts", "utc-logs",
         said == worst,
         f"said {said} is the worst shift, it's {worst}. The fix would go to the wrong people"),
        ("A09", "taps", "double-tap", _close(got.get("taps_per_report"), want["taps_per_report"], 0.05),
         f"{got.get('taps_per_report')} screens per report, it's {want['taps_per_report']}. Are some events in there twice?"),
        ("A10", "worst_store", "", str(got.get("worst_store")) == str(want["worst_store"]),
         f"said store {got.get('worst_store')}, it's {want['worst_store']}"),
    ]


def _feedback_checks(fb):
    out = []
    try:
        p = fb.prompt_for(104, "login")
        opts = p.get("options") or []
        lang = p.get("lang", "en")
        skip = STRINGS.get(lang, STRINGS["en"])["opt_skip"]
        ok = 2 <= len(opts) <= 5 and not p.get("free_text") and skip in opts
        out.append(("F01", "one_tap", "one-tap", ok,
                    "Biju wants buttons he can tap with gloves on, at most five, and a way to skip"))
    except Exception as exc:  # noqa: BLE001
        out.append(("F01", "one_tap", "one-tap", False, f"prompt_for crashed: {type(exc).__name__}: {exc}"))
    for cid, store, lang in (("F02", 102, "ar"), ("F03", 104, "ml"), ("F04", 105, "hi")):
        try:
            q = fb.prompt_for(store, "scan").get("question", "")
            ok = bool(re.search(SCRIPTS[lang], q))
        except Exception:  # noqa: BLE001
            ok = False
        out.append((cid, "store_language", "languages", ok,
                    f"store {store} ({STORES[store]}) has its tablet set to {LANGS[lang]}. The question wasn't in it"))
    try:
        row = fb.record(104, "login", 0, dict(SESSION), NOW)
        named = [k for k in row if re.search(r"user|staff|employee|manager|name|login", k, re.I)]
        named += [k for k, v in row.items() if str(v) == SESSION["user"]]
        # tagged ranked in tested_facts too; the user column is the shared manager login
        out.append(("F05", "no_names", "shared-login", not named,
                    f"logs {', '.join(sorted(set(named)))}. Staff will read that as ranking, and the login is the manager's anyway"))
        out.append(("F06", "where_they_left", "", row.get("store_id") == 104 and row.get("screen") == "login",
                    "the row should say which store and which screen they left on"))
        local = [v for v in row.values() if isinstance(v, str) and re.match(r"2026-11-25T00:15", v)]
        out.append(("F07", "local_time", "utc-logs", bool(local),
                    "the time should be Muscat time (00:15 on the 25th, the night shift), not UTC"))
    except Exception as exc:  # noqa: BLE001
        for cid, lab in (("F05", "no_names"), ("F06", "where_they_left"), ("F07", "local_time")):
            out.append((cid, lab, "", False, f"record crashed: {type(exc).__name__}: {exc}"))
    return out


def _mine(got, path):
    out = []
    for m in json.loads(path.read_text()):
        val = got
        for part in m["key"].split("."):
            val = val.get(part) if isinstance(val, dict) else None
        op, want = m["op"], m["value"]
        ops = {"==": operator.eq, "!=": operator.ne, "<": operator.lt, ">": operator.gt,
               "in": lambda a, b: a in b}
        try:
            ok = bool(ops[op](val, want))
        except (TypeError, KeyError):
            ok = False
        out.append((m["id"], "mine", "", ok, f"{m['key']} is {val!r}. {m.get('why', '')}".strip()))
    return out


def evaluate(solution=False, mode=None, include_mine=True):
    where = HERE / "solution" if solution else EX
    tag = "sol" if solution else "your"
    fb = fde_lib.load(f"r21_{tag}_feedback", where / ("feedback.py" if solution else "tool/feedback.py"))
    an = fde_lib.load(f"r21_{tag}_dropoff", where / ("dropoff.py" if solution else "analysis/dropoff.py"))
    events = EX / "evals" / "december.csv" if mode == "december" else DATA / "events.csv"
    rows = _feedback_checks(fb)
    try:
        got = an.analyse(str(events), str(DATA / "stores.csv"))
        rows += _analysis_checks(got, _truth(events))
        if include_mine and mode is None:
            rows += _mine(got, (HERE / "solution" if solution else EX / "evals") / "mine.json")
    except Exception as exc:  # noqa: BLE001
        rows.append(("A00", "analysis_runs", "", False, f"analyse crashed: {type(exc).__name__}: {exc}"))
    return [{"id": i, "label": lab, "ok": ok, "why": "" if ok else why} for i, lab, _, ok, why in rows]


def tested_facts():
    return {"one-tap", "languages", "ranked", "utc-logs", "training-store", "shared-login", "double-tap"}
