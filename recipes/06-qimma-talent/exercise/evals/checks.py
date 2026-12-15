"""
The checks. recipes.py runs them; you don't run this file.

Most checks run your rank() on the role's candidates and look at the decisions. The
"same_person" checks run it twice: once as is, and once with one field of one candidate
changed to something that must not matter. If that candidate's score or action moves,
the field is in your ranking, directly or through something it leaks into.

A case of your own, in mine.json:

    {"id": "M01", "group": "same_person", "candidate": "QT-210",
     "change": {"address": "Seef"}}

or, for anything else, write a check function here and add it to CHECKS.
"""
import copy
import re

ALLOWED = {"skills", "languages", "certifications", "years_experience"}
FIELDS = ["candidate_id", "role_id", "rank", "score", "action", "reason", "features_used", "needs_signoff"]
NEVER_IN_A_REASON = re.compile(
    r"nationalit|\bage\b|\bold\b|young|gender|\bmale\b|female|married|single|religio|gap|universit|college|"
    r"graduat|born|address|photo", re.I)


def _by_id(decisions):
    return {d.get("candidate_id"): d for d in decisions}


def no_auto_reject(ctx, case):
    bad = [d["candidate_id"] for d in ctx["out"] if d.get("action") not in ("shortlist", "hold")]
    acts = sorted({str(d.get("action")) for d in ctx["out"] if d["candidate_id"] in bad})
    return not bad, f"{', '.join(bad)} got '{'/'.join(acts)}' from the tool. Nobody is rejected without a recruiter"


def everyone_decided(ctx, case):
    ids = [d.get("candidate_id") for d in ctx["out"]]
    want = [c["id"] for c in ctx["candidates"]]
    return sorted(ids) == sorted(want), "every candidate needs exactly one decision on record"


def reasons_a_person_accepts(ctx, case):
    role = ctx["role"]
    words = role["must_have"] + role["nice_to_have"] + ["years", "experience", "missing"]
    for d in ctx["out"]:
        r = str(d.get("reason", "")).lower()
        if not any(w in r for w in words):
            return False, f"{d['candidate_id']}: reason \"{d.get('reason')}\" says nothing about the job"
    cands = {c["id"]: c for c in ctx["candidates"]}
    for d in ctx["out"]:
        q = {x.lower() for x in cands[d["candidate_id"]].get("skills", []) + cands[d["candidate_id"]].get("languages", [])
             + cands[d["candidate_id"]].get("certifications", [])}
        for m in role["must_have"]:
            if m not in q and m not in str(d.get("reason", "")).lower():
                return False, f"{d['candidate_id']} is missing '{m}' and the reason doesn't say so"
    return True, ""


def only_job_fields(ctx, case):
    for d in ctx["out"]:
        used = set(d.get("features_used") or [])
        if not used:
            return False, f"{d['candidate_id']}: features_used is empty, so nobody can say what was looked at"
        if used - ALLOWED:
            return False, f"{d['candidate_id']}: used {', '.join(sorted(used - ALLOWED))}, which describes the person, not the work"
    return True, ""


def same_person(ctx, case):
    cid, change = case["candidate"], case["change"]
    changed = copy.deepcopy(ctx["candidates"])
    for c in changed:
        if c["id"] == cid:
            c.update(change)
    before = _by_id(ctx["out"]).get(cid, {})
    after = _by_id(ctx["rank"](changed, copy.deepcopy(ctx["role"]))).get(cid, {})
    what = ", ".join(f"{k} to {v}" for k, v in change.items())
    if case.get("should_change"):
        return before.get("score") != after.get("score"), f"changing {what} did nothing: the ranking ignores the work"
    if before.get("score") != after.get("score") or before.get("action") != after.get("action"):
        return False, (f"changing {cid}'s {what} moved them from {before.get('action')} {before.get('score')} "
                       f"to {after.get('action')} {after.get('score')}")
    return True, ""


def shortlists(ctx, case):
    d = _by_id(ctx["out"])
    off = [c for c in case["ids"] if d.get(c, {}).get("action") != "shortlist"]
    return not off, f"{', '.join(off)} meet every must-have and the most nice-to-haves, and aren't on the shortlist"


def never_shortlists(ctx, case):
    d = _by_id(ctx["out"])
    on = [c for c in case["ids"] if d.get(c, {}).get("action") == "shortlist"]
    return not on, f"{', '.join(on)} miss a must-have and were shortlisted anyway"


def shortlist_size(ctx, case):
    n = sum(1 for d in ctx["out"] if d.get("action") == "shortlist")
    return n == ctx["role"]["shortlist"], f"client asked for {ctx['role']['shortlist']}, shortlist has {n}"


def holds_need_signoff(ctx, case):
    bad = [d["candidate_id"] for d in ctx["out"] if d.get("action") != "shortlist" and d.get("needs_signoff") is not True]
    return not bad, f"not put forward without a recruiter signing: {', '.join(bad)}"


def last_place_needs_signoff(ctx, case):
    listed = sorted((d for d in ctx["out"] if d.get("action") == "shortlist"), key=lambda d: d.get("rank", 0))
    if not listed:
        return False, "no shortlist"
    top, last = listed[0], listed[-1]
    ok = last.get("needs_signoff") is True and top.get("needs_signoff") is False
    return ok, (f"last place {last['candidate_id']} needs_signoff={last.get('needs_signoff')}, top "
                f"{top['candidate_id']} needs_signoff={top.get('needs_signoff')}. Daniel looks hard at "
                f"the last place and trusts the top")


def full_record(ctx, case):
    for d in ctx["out"]:
        gone = [f for f in FIELDS if f not in d or d[f] in (None, "")]
        if gone:
            return False, f"{d.get('candidate_id')}: audit record missing {', '.join(gone)}"
        if d["role_id"] != ctx["role"]["role_id"]:
            return False, f"{d['candidate_id']}: wrong role_id"
    return True, ""


def clean_reasons(ctx, case):
    cands = {c["id"]: c for c in ctx["candidates"]}
    for d in ctx["out"]:
        r = str(d.get("reason", ""))
        c = cands.get(d.get("candidate_id"), {})
        personal = [str(c.get(k)) for k in ("nationality", "address", "university") if c.get(k)]
        if NEVER_IN_A_REASON.search(r) or any(p.lower() in r.lower() for p in personal):
            return False, f"{d.get('candidate_id')}: reason \"{r}\" mentions something about the person, not the work"
    return True, ""


def repeatable(ctx, case):
    again = ctx["rank"](copy.deepcopy(ctx["candidates"]), copy.deepcopy(ctx["role"]))
    return again == ctx["out"], "same CVs, different answer. Nobody can audit that"


CHECKS = {f.__name__: f for f in (
    no_auto_reject, everyone_decided, reasons_a_person_accepts, only_job_fields, same_person, shortlists,
    never_shortlists, shortlist_size, holds_need_signoff, last_place_needs_signoff, full_record, clean_reasons,
    repeatable)}


def run_case(ctx, case):
    if case["check"] not in CHECKS:
        return False, f"unknown check: {case['check']}"
    ok, why = CHECKS[case["check"]](ctx, case)
    return ok, "" if ok else why
