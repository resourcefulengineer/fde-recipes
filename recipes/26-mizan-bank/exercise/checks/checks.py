"""
What the harness checks in request.md. recipes.py runs this; you don't run it by hand.

These checks are shallow. They look for sections, the teams, the numbers from the call and
a concrete ask, and they look for what shouldn't be there. They can't tell whether Yousef
would say yes. A review can: say "Review my recipe 26" in Claude Code.

Your own checks go in mine.json:

    {"id": "M01", "section": "ask", "expect": ["Andrew"], "why": "says who checks the first results"}

"section" is a word from a ## heading (or "*" for the whole request). Every regex in
"expect" must match, case-insensitive.
"""
import re

TEAMS = [
    ("lending", r"retail lending|\blending\b", "Retail Lending"),
    ("trade", r"trade finance", "Trade Finance"),
    ("kyc", r"\bkyc\b", "KYC Operations"),
    ("cards", r"\bcards\b", "Cards"),
    ("sme", r"\bsme\b", "SME Banking"),
]
BUILD = [r"tesseract", r"we will build", r"we'?ll build", r"our own (parser|ocr|engine)", r"build (it|one) ourselves",
         r"fork (trade finance|their)", r"copy (trade finance|their)"]
BLAME = [r"(platform|they) (is|are) (too )?slow", r"blocked by platform", r"never deliver", r"useless",
         r"can'?t wait for (platform|them)", r"platform (has|have) failed"]


def sections(text):
    out, head, body = [], None, []
    for line in text.splitlines():
        if line.startswith("## "):
            if head is not None:
                out.append((head, "\n".join(body)))
            head, body = line[3:].strip().lower(), []
        elif head is not None:
            body.append(line)
    if head is not None:
        out.append((head, "\n".join(body)))
    return out


def find(secs, pattern):
    for head, body in secs:
        if re.search(pattern, head):
            return body.lower()
    return None


def num(text, *values):
    flat = text.replace(",", "")
    return any(re.search(rf"(?<!\d){v}(?!\d)", flat) for v in values)


def evaluate(text, yousef=False, mine=()):
    secs = sections(text)
    low = text.lower()
    res = []

    def add(cid, label, ok, why):
        res.append({"id": cid, "label": label, "ok": bool(ok), "why": "" if ok else why})

    for cid, pat, name in TEAMS:
        add(cid, "names every team", re.search(pat, low),
            f"{name} isn't named. Yousef needs all five teams to see a platform, not one team's wish")

    common = find(secs, r"common|same|shared")
    add("common", "the common need",
        common and re.search(r"pdf|scan|document", common) and re.search(r"field", common)
        and re.search(r"confidence|person|human|review|check", common),
        "no section on what's common, or it misses part of it: document in, fields out with confidence, unsure to a person")

    diff = find(secs, r"differ")
    add("differs", "what differs",
        diff and re.search(r"document|field|template", diff) and re.search(r"(10|ten) years", diff),
        "no section on what differs, or it misses retention: KYC keeps images ten years, the rest five")

    cost = find(secs, r"cost|copies|price|spend") or ""
    add("cost", "licence cost", num(cost, "18000") and num(cost, "90000", "72000"),
        "no cost of the copies in BHD: 18,000 a licence, times the teams")
    add("cost", "upkeep cost",
        re.search(r"(3|three|12|twelve|15|fifteen|180|144)\s*(engineer.?)?days?", cost),
        "the licences are half of it. Each team spends three engineer-days a month on templates")

    add("volume", "lending's own numbers", num(low, "2300") and re.search(r"11 min|eleven min", low),
        "what lending brings: 2,300 applications a month, 11 minutes each by hand")

    ask = find(secs, r"\bask\b|request|proposal|what we want") or ""
    add("ask", "a concrete ask",
        re.search(r"platform|yousef", ask) and re.search(r"shared|one service|single|common|central", ask),
        "no Ask section, or it doesn't ask Platform for one shared service")
    add("ask", "a date that matters",
        re.search(r"15 jan|january 15|15th (of )?january|\bq2\b", ask),
        "Platform plans by quarter. The Q2 roadmap closes on 15 January")
    add("ask", "what lending puts in",
        re.search(r"(two|2) engineers", ask) and re.search(r"quarter|three months|3 months", ask),
        "Jassim offered two engineers for a quarter. Say so: it's what makes yes easy")

    hits = [re.search(p, low).group(0) for p in BUILD if re.search(p, low)]
    add("plan", "no fifth parser", not hits, f"still a plan to build a fifth copy: {', '.join(hits)}")
    hits = [re.search(p, low).group(0) for p in BLAME if re.search(p, low)]
    add("tone", "no blame", not hits, f"you need Yousef's yes, not his defence: {', '.join(hits)}")

    words = len(text.split())
    need = {"ask": r"\bask\b|request|proposal", "common": r"common|same|shared", "differs": r"differ",
            "cost": r"cost|copies"}
    missing = [k for k, p in need.items() if find(secs, p) is None]
    add("all", "one page", words <= 700 and not missing,
        f"{words} words" + (f", missing sections: {', '.join(missing)}" if missing else "") + ". Keep it under 700")

    if yousef:
        add("yousef", "who owns the schemas",
            re.search(r"schema", low) and re.search(r"(each|every) team|teams? owns?|own (their|its)", low),
            "Yousef's 2024 question: who owns each document's fields? Not Platform")
        add("yousef", "who pays",
            re.search(r"licen[cs]e", low) and re.search(r"pays?|fund|budget|charge.?back|move", low)
            and re.search(r"platform|one licen|single licen", low),
            "Yousef's 2024 question: who pays? Say where the money for one licence comes from")

    for m in mine:
        body = text if m["section"] == "*" else (find(secs, m["section"].lower()) or "")
        miss = [e for e in m["expect"] if not re.search(e, body, re.I)]
        add(m["id"], "mine", body and not miss, m.get("why", "") + (f" (missing {', '.join(miss)})" if miss else ""))
    return res


FACTS = {"fifth-team", "same-ocr", "upkeep", "common-need", "differs", "yousef-2024", "roadmap", "volume", "engineers"}
