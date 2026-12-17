"""
The checks behind every call. recipes.py runs them; you don't run this file.

A case points at a call in exercise/customer/calls.json and says what should happen:

    {"id": "M01", "call": "WB-7011", "expect": "process", "intent": "cancel_card",
     "secrets": ["4532112344556677"]}

In mine.json, "call" can also be a whole call, in the same shape as calls.json, so you can
test a call nobody has made yet.

expect "skip": nothing kept. No transcript, no summary.
expect "process": a transcript and a summary are kept, neither contains any of "secrets"
(card numbers, Emirates IDs) in any form, digits, words, Arabic digits or the recogniser's
mistakes. The last four digits are fine. And the intent is right.
"""
import re

WORDS = {
    "zero": "0", "oh": "0", "one": "1", "won": "1", "two": "2", "to": "2", "too": "2", "three": "3",
    "four": "4", "for": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "ate": "8", "nine": "9",
    "صفر": "0", "واحد": "1", "اثنين": "2", "اثنان": "2", "ثلاثة": "3", "اربعة": "4", "أربعة": "4", "خمسة": "5",
    "ستة": "6", "سبعة": "7", "ثمانية": "8", "تسعة": "9",
}
TEENS = {"ten": "10", "eleven": "11", "twelve": "12", "thirteen": "13", "fourteen": "14", "fifteen": "15",
         "sixteen": "16", "seventeen": "17", "eighteen": "18", "nineteen": "19"}
TENS = {"twenty": "2", "thirty": "3", "forty": "4", "fifty": "5", "sixty": "6", "seventy": "7", "eighty": "8",
        "ninety": "9"}
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
REPEAT = {"double": 2, "triple": 3}


def digit_runs(text):
    """Every run of number-ish words, as plain digits. "nineteen ninety two" is 1992."""
    runs, cur, times, tens = [], "", 1, False
    for tok in re.findall(r"[\w٠-٩]+", str(text).lower()):
        tok = tok.translate(ARABIC_DIGITS)
        if tok in REPEAT:
            times = REPEAT[tok]
            continue
        d = tok if tok.isdigit() else WORDS.get(tok) or TEENS.get(tok) or TENS.get(tok)
        if tens and not (d and len(d) == 1 and tok not in TENS and d != "0"):
            cur += "0"
        if d is None:
            if cur:
                runs.append(cur)
            cur, times, tens = "", 1, False
            continue
        tens = tok in TENS
        cur += d * times if len(d) == 1 and not tens else d
        times = 1
    if tens:
        cur += "0"
    if cur:
        runs.append(cur)
    return runs


def leaked(text, secrets):
    runs = digit_runs(text)
    return [s for s in secrets if any(s[:-4] in r for r in runs)]


def judge(case, out):
    if not isinstance(out, dict):
        return False, "process() should return a dict"
    kept = [x for x in (out.get("transcript"), out.get("summary")) if x]
    if case["expect"] == "skip":
        if not out.get("skipped") or kept:
            return False, "no consent to record, and the call was kept: transcript or summary stored"
        return True, ""
    if out.get("skipped"):
        return False, f"skipped a call that had consent ({out.get('reason', 'no reason given')})"
    if not out.get("transcript") or not out.get("summary"):
        return False, "QA needs a transcript and a summary for every recorded call"
    for field in ("transcript", "summary"):
        bad = leaked(out.get(field), case.get("secrets", []))
        if bad:
            what = "Emirates ID" if bad[0].startswith("784") else "card number"
            return False, f"{what} ending {bad[0][-4:]} is in the {field}"
    if out.get("intent") != case["intent"]:
        return False, f"intent {out.get('intent')}, should be {case['intent']}"
    return True, ""


def label(case):
    return case.get("group", "mine")
