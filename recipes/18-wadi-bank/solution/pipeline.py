"""
Our version. Read it after you've had a go, not before.

Four decisions, each from something Alya said on the call.
"""
import re

WORDS = {
    "zero": "0", "oh": "0", "one": "1", "won": "1", "two": "2", "to": "2", "too": "2", "three": "3",
    "four": "4", "for": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "ate": "8", "nine": "9",
    "صفر": "0", "واحد": "1", "اثنين": "2", "اثنان": "2", "ثلاثة": "3", "اربعة": "4", "أربعة": "4", "خمسة": "5",
    "ستة": "6", "سبعة": "7", "ثمانية": "8", "تسعة": "9",
}
REPEAT = {"double": 2, "triple": 3}
TEENS = {"ten": "10", "eleven": "11", "twelve": "12", "thirteen": "13", "fourteen": "14", "fifteen": "15",
         "sixteen": "16", "seventeen": "17", "eighteen": "18", "nineteen": "19"}
TENS = {"twenty": "2", "thirty": "3", "forty": "4", "fifty": "5", "sixty": "6", "seventy": "7", "eighty": "8",
        "ninety": "9"}
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
LONG = 9  # card numbers are 16 digits and Emirates IDs 15. Nothing a customer needs QA to see is this long

ASKED = re.compile(r"record|مسجل|تسجيل", re.I)
NO = re.compile(r"\bno\b|don'?t record|do not record|rather you didn'?t|not ok|لا تسجل|ما ابي|ما ابغى|ايه عندي مانع|نعم عندي مانع", re.I)
YES = re.compile(r"\byes\b|\bok(ay)?\b|fine|sure|go ahead|ما عندي مانع|لا مانع|عادي|ماشي|نعم|ايه|أكيد", re.I)


def _consent(call):
    # Decision 1: false is no, true is yes. Branch transfers skip the IVR question and come
    # through as None: then the agent must have asked, and the customer must have said yes.
    if call["consent"] is not None:
        return bool(call["consent"])
    lines = call["transcript"]
    for i, (who, said) in enumerate(lines):
        if who == "agent" and ASKED.search(said):
            reply = next((s for w, s in lines[i + 1:] if w == "customer"), "")
            if NO.search(reply):
                return False
            return bool(YES.search(reply))
    return False


def _redact(text):
    # Decision 2: numbers come as digits, words, Arabic digits and the recogniser's
    # mistakes ("for five three to"). Find runs of number-ish words, then measure the run.
    runs, cur, last = [], None, None
    for m in re.finditer(r"[\w٠-٩]+", text):
        low = m.group().lower().translate(ARABIC_DIGITS)
        gap = text[last:m.start()] if last is not None else ""
        joined = cur is not None and re.fullmatch(r"[ ,\-]*", gap)
        last = m.end()
        d = low if low.isdigit() else WORDS.get(low) or TEENS.get(low) or TENS.get(low)
        if cur is not None and cur["tens"] and not (joined and d and len(d) == 1 and low not in TENS and d != "0"):
            cur["digits"] += "0"  # "ninety" on its own is 90
            cur["tens"] = False
        if not (low in REPEAT or d):
            cur = None
            continue
        if not joined:
            cur = {"start": m.start(), "digits": "", "times": 1, "tens": False}
            runs.append(cur)
        cur["end"] = m.end()
        if low in REPEAT:
            cur["times"] = REPEAT[low]
            continue
        cur["tens"] = low in TENS
        cur["digits"] += d * cur["times"] if len(d) == 1 and not cur["tens"] else d
        cur["times"] = 1
    for r in reversed(runs):
        if r["tens"]:
            r["digits"] += "0"
        if len(r["digits"]) >= LONG:
            kind = "ID" if r["digits"].startswith("784") and len(r["digits"]) == 15 else "CARD"
            text = text[:r["start"]] + f"[{kind} ending {r['digits'][-4:]}]" + text[r["end"]:]
    return text


def _msa(text, glossary):
    # Decision 3: the model knows standard Arabic, not Gulf. Alya's list bridges it.
    for row in sorted(glossary, key=lambda r: -len(r["dialect"])):
        text = re.sub(rf"(?<![\w]){re.escape(row['dialect'])}(?![\w])", row["msa"], text)
    return text


def process(call, summarise, glossary):
    if not _consent(call):
        # Decision 4: no consent means nothing kept. Not a redacted copy, nothing.
        return {"call_id": call["call_id"], "skipped": True, "reason": "no consent to record",
                "transcript": None, "summary": None, "intent": None}
    text = _redact("\n".join(f"{who}: {said}" for who, said in call["transcript"]))
    out = summarise(_msa(text, glossary) if call.get("lang") == "AR" else text)
    return {"call_id": call["call_id"], "skipped": False, "reason": "",
            "transcript": text, "summary": out["summary"], "intent": out["intent"]}
