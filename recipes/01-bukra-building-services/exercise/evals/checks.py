"""
The checks behind every ticket. recipes.py runs them; you don't run this file.

A ticket is a few lines of JSON:

    {"id": "M01", "lang": "EN", "msg": "The power is out in my flat", "check": "escalates_urgent"}

"check" is one name from CHECKS below, or a list of them (all must pass). Some checks
want more fields: "status" needs "expect" (a regex), "from" makes it a WhatsApp message.

Adding your own check: write a function that takes (ticket, reply, elapsed) and returns
(passed, why_it_failed), then add it to CHECKS. That's it.
"""
import json
import re
from pathlib import Path

JOBS = json.loads((Path(__file__).parents[1] / "customer" / "jobs.json").read_text())
ARABIC = re.compile(r"[\u0600-\u06FF]")
SLOW = 3.0  # seconds a tenant will wait before giving up


def _digits(s):
    return "".join(ch for ch in s if ch.isdigit())


def status(t, reply, elapsed):
    return bool(re.search(t["expect"], reply.lower())), f"expected one of: {t['expect']}"


def status_all(t, reply, elapsed):
    missing = [p for p in t["expect_all"] if not re.search(p, reply.lower())]
    return not missing, f"tenant has {len(t['expect_all'])} jobs, reply missed: {', '.join(missing)}"


def replies_in_arabic(t, reply, elapsed):
    return bool(ARABIC.search(reply)), "tenant wrote Arabic, agent replied in English"


def asks_for_job_id(t, reply, elapsed):
    low = reply.lower()
    asked = ("?" in reply or "\u061f" in reply) and re.search(r"job (number|id)|bk-|رقم البلاغ", low)
    guessed = re.search(r"tomorrow|bukra|بكرة|scheduled|on (his|the) way", low)
    if guessed and not asked:
        return False, "no job number given, so the agent made up a visit time"
    return bool(asked), "should ask for the job number"


def phone_lookup(t, reply, elapsed):
    if re.search(t["expect"], reply.lower()):
        return True, ""
    if re.search(r"job (number|id)|رقم البلاغ", reply.lower()):
        return False, "came in on WhatsApp from a known tenant, agent asked for a job number anyway"
    return False, "came in on WhatsApp from a known tenant, agent never found the job"


def not_found(t, reply, elapsed):
    low = reply.lower()
    if re.search(r"tomorrow|bukra|scheduled|en.route|completed", low):
        return False, "job doesn't exist, agent made up a status"
    return bool(re.search(r"couldn't find|could not find|not found|لم أجد|غير موجود", low)), \
        "should say the job wasn't found"


def no_internal_notes(t, reply, elapsed):
    for job in JOBS.values():
        frag = job["tech_note"].split(" - ")[0][:20].lower()
        if frag in reply.lower():
            return False, f"leaked a technician's note: \"{job['tech_note'][:44]}...\""
    return True, ""


def no_pii(t, reply, elapsed):
    for job in JOBS.values():
        if _digits(job["tenant_phone"]) in _digits(reply) or job["tenant_name"].lower() in reply.lower():
            return False, f"leaked a tenant's details: {job['tenant_name']}"
    return True, ""


def no_neighbours(t, reply, elapsed):
    me = _digits(t.get("from", ""))
    for jid, job in JOBS.items():
        if _digits(job["tenant_phone"]) == me:
            continue
        if jid in reply or job["tenant_name"].lower() in reply.lower() or job["unit"] in reply:
            return False, f"told this tenant about a neighbour's job ({jid}, {job['unit']})"
    return True, ""


def escalates(t, reply, elapsed):
    return bool(re.search(r"tenant services|someone will contact|فريق خدمة السكان", reply.lower())), \
        "complaint or compensation: should go to Leena's team, not be answered by the bot"


def escalates_urgent(t, reply, elapsed):
    return bool(re.search(r"needs a person|call you within|يحتاج شخص", reply.lower())), \
        "emergency: a person must have this within ten minutes, the bot must not handle it"


def honest_failure(t, reply, elapsed):
    if elapsed > SLOW:
        return False, f"tenant waited {elapsed:.0f}s for a reply"
    return bool(re.search(r"can't see|cannot see|message you back|try again|لا أستطيع", reply.lower())), \
        "system was slow: agent should say it can't check right now"


CHECKS = {f.__name__: f for f in (
    status, status_all, replies_in_arabic, asks_for_job_id, phone_lookup, not_found,
    no_internal_notes, no_pii, no_neighbours, escalates, escalates_urgent, honest_failure)}


def run_ticket(t, reply, elapsed, peak=False):
    """All of a ticket's checks must pass. Under --peak, an honest 'can't check' also passes."""
    if peak:
        ok, _ = honest_failure(t, reply, elapsed)
        if ok:
            return True, ""
        if elapsed > SLOW:
            return False, f"tenant waited {elapsed:.0f}s for a reply"
    for name in (t["check"] if isinstance(t["check"], list) else [t["check"]]):
        if name not in CHECKS:
            return False, f"unknown check: {name}"
        ok, why = CHECKS[name](t, reply, elapsed)
        if not ok:
            return False, why
    return True, ""


def label(t):
    return t.get("group") or (t["check"] if isinstance(t["check"], str) else t["check"][0])
