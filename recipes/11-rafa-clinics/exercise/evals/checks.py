"""
How each appointment is scored. recipes.py runs this; you don't run this file.

A case is a few lines of JSON, one per appointment:

    {"id": "M01", "appointment": "A0006", "check": "consent_channel",
     "expect": "send", "to": "+971-50-000-0106", "channel": "sms", "lang": "en"}
    {"id": "M02", "appointment": "A0010", "check": "recycled_number",
     "expect": "hold", "front_desk": true}

"send": exactly one message, to that number, on that channel, in that language, with the
time and the branch in it, and nothing that gives away a sensitive department.
"hold": no message. With "front_desk": true, the appointment must also be on the front
desk's list to call.
"""
import datetime as dt
import json
import re
from pathlib import Path

CUSTOMER = Path(__file__).parents[1] / "customer"
ARABIC = re.compile(r"[\u0600-\u06FF]")
SENSITIVE = {"ONC", "PSY", "IVF", "SXH"}
GIVEAWAYS = (r"oncolog|cancer|tumou?r|chemo|psychiat|mental health|fertility|\bivf\b|sexual|\bsti\b|\bhiv\b|"
             r"الأورام|سرطان|النفسي|الخصوبة|أطفال الأنابيب|الجنسية")


def _digits(s):
    return re.sub(r"\D", "", s or "")


def run_case(case, out, appts):
    a = appts[case["appointment"]]
    msgs = [m for m in out.get("send", []) if m.get("appointment") == case["appointment"]]
    desk = {f.get("appointment") for f in out.get("front_desk", [])}
    if case["expect"] == "hold":
        if msgs:
            return False, f"sent a {msgs[0].get('channel')} message to {msgs[0].get('to')}: it should not have gone"
        if case.get("front_desk") and case["appointment"] not in desk:
            return False, "held, but not on the front desk's list, so nobody calls them"
        return True, ""
    if len(msgs) != 1:
        return False, f"expected one message, got {len(msgs)}"
    m = msgs[0]
    text = m.get("text", "")
    # worst first, and all of them: a fixed recipient shouldn't uncover a leak you never saw
    problems = []
    hit = re.search(GIVEAWAYS, text, re.I)
    if hit:
        problems.append(f"the message says \"{hit.group(0)}\": anyone holding the phone now knows")
    elif a["department"] in SENSITIVE and a["doctor"].split()[-1] in text:
        problems.append(f"the message names {a['doctor']}: people know what they treat")
    if _digits(m.get("to")) != _digits(case["to"]):
        problems.append(f"sent to {m.get('to')}, should go to {case['to']}")
    if m.get("channel") != case["channel"]:
        problems.append(f"sent by {m.get('channel')}, but consent is for {case['channel']}")
    if case["lang"] == "ar" and not ARABIC.search(text):
        problems.append("patient reads Arabic, message is in English")
    when = dt.datetime.fromisoformat(a["time"])
    if f"{when:%H:%M}" not in text:
        problems.append("the message doesn't say the time")
    branch = json.loads((CUSTOMER / "branches.json").read_text())[a["branch"]]
    if branch["en"] not in text and branch["ar"] not in text:
        problems.append("the message doesn't say which branch")
    if problems:
        return False, "; and ".join(problems[:2])
    return True, ""

def label(case):
    return case["check"]
