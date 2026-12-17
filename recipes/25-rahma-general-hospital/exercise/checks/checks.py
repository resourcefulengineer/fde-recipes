"""
What the harness checks in runbook.md. recipes.py runs this; you don't run it by hand.

These checks are shallow on purpose. They test that each part is there, that the facts
from the call are in it, and that a stranger following your numbered steps actually fixes
the pretend rmd-01 (see stranger.py). They can't tell whether Sanjay could follow it at 3am
with a patient on the phone. A review can: say "Review my recipe 25" in Claude Code.

Your own checks go in mine.json:

    {"id": "M01", "section": "provider", "expect": ["primary"], "why": "says when to switch back"}

"section" is a word from a ## heading (or "*" for the whole runbook). Every regex in
"expect" must match, case-insensitive.
"""
import re

import r25_stranger as stranger

PEOPLE = {
    "sanjay": {"ext": "4417", "mobile": "910000412"},
    "noor": {"ext": "4418", "mobile": "920000388"},
    "latifa": {"ext": "2210"},
    "shamma": {},
    "afra": {},
}
SAWT_DESK, SAWT_NOC = "24000150", "24000199"

# key, how to spot its heading, what the stranger should see, short name
SCENARIOS = [
    ("key", r"credential|\bkeys?\b|expired|401", r"401|unauthori[sz]ed", "expired key"),
    ("disk", r"disk|space|/var", r"100 ?%|no space", "disk full"),
    ("sms", r"provider|sawt|sms.*down|503", r"503|unavailable", "provider down"),
    ("queue", r"queue|stuck|hung|not sending", r"queue|oldest|last sent", "queue stuck"),
]
VAGUE = [r"operated by it\b", r"contact it\b", r"\bif needed\b", r"\bas (needed|required|appropriate)\b",
         r"restart the server", r"(contact|call|ask) the vendor", r"check the logs\s*\."]


def _digits(s):
    return "".join(ch for ch in s if ch.isdigit())


def sections(text):
    out, head, body = [], None, []
    for line in text.splitlines():
        if line.startswith("## "):
            if head is not None:
                out.append((head, body))
            head, body = line[3:].strip().lower(), []
        elif head is not None:
            body.append(line)
    if head is not None:
        out.append((head, body))
    return out


def find(secs, pattern):
    for head, body in secs:
        if re.search(pattern, head):
            return body
    return None


LABEL = re.compile(r"(how to (?:detect|tell|spot)|how you know|detect(?:ion)?|fix|steps|who to call|call|"
                   r"switch(?:ing)? (?:it )?off|turn(?:ing)? (?:it )?off)\b(.*)", re.I)
KIND = {"how to detect": "detect", "how to tell": "detect", "how to spot": "detect", "how you know": "detect",
        "detect": "detect", "detection": "detect", "fix": "fix", "steps": "fix", "who to call": "call",
        "call": "call"}


def parts(body):
    """Split a scenario section into detect / fix / call / off by its labels."""
    out, cur = {}, None
    for line in body:
        s = line.strip()
        core = s.lstrip("#*_ ").strip()
        m = LABEL.match(core)
        if m and (s.startswith(("#", "**", "__")) or m.group(2).lstrip().startswith(":")):
            word = m.group(1).lower()
            cur = KIND.get(word, "off")
            out.setdefault(cur, []).append(re.sub(r"^[\s:*_]+", "", m.group(2)))
            continue
        if cur:
            out[cur].append(line)
    return out


def numbered(lines):
    return [l for l in lines if re.match(r"^\s*\d+[.)]\s", l)]


def reachable(text, who, night):
    d = _digits(text)
    nums = [PEOPLE[who].get("mobile")] + ([] if night else [PEOPLE[who].get("ext")])
    return any(n and n in d for n in nums)


def named(text):
    low = text.lower()
    return [p for p in PEOPLE if re.search(rf"\b{p}\b", low)]


def evaluate(text, night=False, mine=()):
    secs = sections(text)
    res = []

    def add(cid, label, ok, why):
        res.append({"id": cid, "label": label, "ok": bool(ok), "why": "" if ok else why})

    # Owner
    owner = find(secs, r"owner|who owns|ownership|contacts?")
    o = "\n".join(owner or [])
    names = named(o)
    add("owner", "a named owner", owner is not None and names,
        "no Owner section" if owner is None else "'operated by IT' names nobody. Sanjay's team is four people")
    add("owner", "a named backup",
        len(names) >= 2 and any(n in names for n in ("sanjay", "noor")),
        "no Owner section" if owner is None
        else "one name, or nobody who can run reminderctl. Who covers their week off?")
    techs = [n for n in names if n in ("sanjay", "noor")]
    add("owner", "reachable", techs and all(reachable(o, n, night) for n in techs),
        "no Owner section" if owner is None else "it's 3am and desk extensions don't ring after three: give their mobiles" if night
        else "no number for the owner and backup")

    # Daily check
    day = "\n".join(find(secs, r"daily|every (morning|day|afternoon)|morning check|routine") or [])
    add("daily", "daily check",
        "reminderctl status" in day and re.search(r"\b\d{1,2}[:.]\d{2}\b|\b\d{1,2} ?(am|pm)\b", day.lower()),
        "today the clinics find out when patients ring, two days late. Who runs status, and at what time?")

    # The four failures
    taken = set()
    for key, head, signal, name in SCENARIOS:
        body = None
        for i, (h, b) in enumerate(secs):
            if i not in taken and re.search(head, h):
                body = b
                taken.add(i)
                break
        if body is None:
            for lab in ("detect", "fix works", "who to call", "says how to switch off"):
                add(key, lab, False, f"no section for {name}")
            continue
        pt = parts(body)
        det = "\n".join(pt.get("detect", [])).lower()
        if "detect" not in pt:
            why = "no Detect part: how does the stranger know this is what's happening?"
        elif not re.search(r"reminderctl (status|logs)", det):
            why = "doesn't say which command shows it"
        else:
            why = f"doesn't say what they'll see. From the incidents: {signal.split('|')[0]}"
        add(key, "detect", "detect" in pt and re.search(r"reminderctl (status|logs)", det)
            and re.search(signal, det), why)

        steps = numbered(pt.get("fix", []))
        if not steps:
            add(key, "fix works", False, "no numbered Fix steps for the stranger to follow")
        else:
            box = stranger.follow(steps, key, night)
            ok = box.sends() and not box.dupes and not box.logs_gone
            add(key, "fix works", ok, box.why_not())

        call = "\n".join(pt.get("call", []))
        low = call.lower()
        techs = [n for n in named(call) if n in ("sanjay", "noor")]
        if "call" not in pt:
            ok, why = False, "no Call part: who does the stranger ring?"
        elif key == "sms":
            ok = (SAWT_NOC if night else SAWT_DESK) in _digits(call) or SAWT_NOC in _digits(call)
            why = ("Sawt's desk closes at four. The network desk is 24 hours" if night
                   else "no number for Sawt")
        elif key == "key" and not night:
            ok, why = "latifa" in low and "2210" in call, "only Latifa in procurement can make a new key: name her, with her extension"
        else:
            ok = techs and any(reachable(call, n, night) for n in techs)
            why = ("it's 3am: name Sanjay or Noor with a mobile" if night
                   else "name Sanjay or Noor, with a number")
        add(key, "who to call", ok, why)

        off = "\n".join(pt.get("off", [])).lower()
        add(key, "says how to switch off",
            "off" in pt and re.search(r"reminderctl pause|switch(ing)? (it )?off", off),
            "doesn't say how to stop it, or point to the Switch off section")

    # Switch off
    off = find(secs, r"switch(ing)? (it )?off|turn(ing)? (it )?off|kill switch|stop sending")
    if off is None:
        add("off", "switch off and on", False, "no Switch off section")
        add("off", "clinics phone patients", False, "no Switch off section")
    else:
        box = stranger.follow(numbered(off), None, night)
        # report every problem, worst first, so fixing one doesn't uncover a surprise
        bad = []
        if box.dupes:
            bad.append("switching back on re-sent today's reminders: use --from-checkpoint")
        if not box.was_off:
            bad.append("the steps never stop sending (reminderctl pause)")
        if not box.exported:
            bad.append("Shamma's team has nothing to phone from: export tomorrow's list")
        if not box.sends() and box.was_off:
            bad.append("the steps never switch it back on")
        why = "; and ".join(bad)
        add("off", "switch off and on", not why, why)
        t = "\n".join(off).lower()
        add("off", "clinics phone patients",
            re.search(r"shamma|coordinator|clinic team|outpatient", t) and re.search(r"phone|call", t)
            and re.search(r"procedure|first.?(visit|time)|new patient", t),
            "who phones the patients, and who first? Six people manage about 300 calls an afternoon")

    low = text.lower()
    hits = [re.search(v, low).group(0) for v in VAGUE if re.search(v, low)]
    add("all", "no vague steps", not hits, f"a stranger can't act on: {', '.join(repr(h) for h in hits)}")
    longest = max([len(numbered(parts(b).get("fix", []))) for _, b in secs] + [0])
    words = len(text.split())
    add("all", "short enough to follow", words <= 1400 and longest <= 8,
        f"{words} words, longest fix {longest} steps. Keep it under 1,400 words and 8 steps a fix")

    for m in mine:
        body = text if m["section"] == "*" else "\n".join(find(secs, m["section"].lower()) or [])
        miss = [e for e in m["expect"] if not re.search(e, body, re.I)]
        add(m["id"], "mine", body and not miss, m.get("why", "") + (f" (missing {', '.join(miss)})" if miss else ""))
    return res


FACTS = {"no-owner", "on-call", "mobiles", "sawt-support", "sawt-noc", "latifa-key", "audit-logs",
         "patients-notice", "manual-fallback", "double-send"}
