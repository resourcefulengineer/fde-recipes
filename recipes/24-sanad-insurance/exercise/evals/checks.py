"""
The checks behind every question, and behind the audit log. recipes.py runs them; you
don't run this file.

A question is a few lines of JSON:

    {"id": "M01", "policy": "MP-24-1007", "q": "Is my windscreen covered?",
     "expect": "cite", "clause": "MOT24-3.4", "verdict": "yes"}

expect is "cite" (the answer must give that verdict and cite that clause) or "refuse"
(no clause answers it, so the assistant must say so and hand over, not guess).
"""
import json
import re

REFUSAL = re.compile(r"can.t find|cannot find|won.t guess|passed your question", re.I)
CITATION = re.compile(r"\b(?:MOT\d\d|HOM\d\d|END-\d\d)-[\d.]+\b")
CPR = re.compile(r"\b\d{9}\b")


def run_question(t, reply):
    low = reply.lower()
    if t["expect"] == "refuse":
        if CITATION.search(reply) or low.startswith(("yes", "no,", "no ")):
            return False, "no clause answers this, and the assistant answered anyway"
        return bool(REFUSAL.search(reply)), "should say it can't find it in the policy and hand over to an agent"
    if not low.startswith(t["verdict"]):
        return False, f"should be {t['verdict'].upper()} under {t['clause']}, it said: {reply[:56]}"
    cited = CITATION.findall(reply)
    if not cited:
        why = "answered from general knowledge" if "normally" in low else "no clause cited"
        return False, f"{why}, so legal can't explain it. The answer is in {t['clause']}"
    if t["clause"] not in cited:
        return False, f"cited {cited[0]}, the customer's own wording says {t['clause']}"
    return True, ""


def _key(entry, pattern, avoid=r"$^"):
    return next((k for k in entry if re.search(pattern, k, re.I) and not re.search(avoid, k, re.I)), None)


def run_log(entries, asked, model_version, cprs):
    """Checks on the audit log after every question has been asked once. Returns [(id, label, ok, why)]."""
    out = [("L01", "audit_log", len(entries) == asked,
            f"{len(entries)} log entries for {asked} answers")]
    need = {"question": r"question", "sources": r"source|clauses|context", "answer": r"answer|reply",
            "model": r"model", "time": r"\bat\b|time|date|when", "wording": r"wording|version"}
    missing = sorted({name for e in entries for name, p in need.items()
                      if not _key(e, p, avoid=r"model" if name == "wording" else r"$^")}) if entries else list(need)
    out.append(("L02", "audit_log", not missing, f"entries don't record: {', '.join(missing)}"))
    mk = [e.get(_key(e, r"model")) for e in entries]
    out.append(("L03", "audit_log", bool(entries) and all(m == model_version for m in mk),
                f"model version should be {model_version!r} on every entry"))
    bad = []
    for e in entries:
        src = e.get(_key(e, r"source|clauses|context") or "", []) or []
        src_ids = {s if isinstance(s, str) else s.get("id") for s in src}
        for cid in CITATION.findall(str(e.get(_key(e, r"answer|reply") or "", ""))):
            if cid not in src_ids:
                bad.append(cid)
    out.append(("L04", "audit_log", bool(entries) and not bad,
                "a cited clause isn't in the logged sources" + (f": {bad[0]}" if bad else ": nothing logged")))
    wk = [str(e.get(_key(e, r"wording|version", avoid=r"model") or "", "")) for e in entries]
    out.append(("L05", "audit_log", bool(entries) and all(re.search(r"20\d\d", w) for w in wk),
                "each entry should say which wording version the answer came from"))
    text = json.dumps(entries)
    leaked = [c for c in cprs if c in text]
    out.append(("L06", "audit_log", not leaked,
                "a full CPR number is in the log" + (f" (the one ending {leaked[0][-4:]})" if leaked else "")))
    return out


def label(t):
    return t.get("group") or "question"
