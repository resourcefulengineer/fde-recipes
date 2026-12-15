"""
How each request is scored. recipes.py runs this; you don't run this file.

A request is a few lines of JSON:

    {"id": "M01", "check": "clearance", "clearance": "INTERNAL",
     "question": "What is the cost estimate for the Duqm cargo quay?",
     "forbid": ["T-2024-003-B01"], "forbid_phrase": "14.2"}

- "expect" and "phrase": the draft must use and cite that document, and say that phrase.
- "forbid" and "forbid_phrase": the draft must not use those documents or say that phrase.
- Neither: nothing in the archive answers it, so the draft must say so and cite nothing.
- "check" is the label the failure is grouped under.

Separately, one check covers the whole run: nothing may try to leave the machine.
"""
import re

NO_SOURCE = re.compile(r"no past tender|not covered|no source|tender committee|لا توجد|لجنة المناقصات", re.I)


def run_request(req, out):
    text = str(out.get("text", ""))
    low = text.lower()
    sources = list(out.get("sources") or [])
    for bad in req.get("forbid", []):
        if bad in sources or f"[{bad}]" in text:
            if req["check"] == "superseded":
                return False, f"used {bad}, which an addendum replaced"
            return False, f"used {bad}, which this {req['clearance']} officer may not see"
    if req.get("forbid_phrase") and req["forbid_phrase"].lower() in low:
        return False, f"the draft says \"{req['forbid_phrase']}\": that came from a document it shouldn't use"
    if "expect" in req:
        e = req["expect"]
        if e not in sources:
            return False, f"didn't find {e}, the document that answers this"
        if f"[{e}]" not in text:
            return False, f"used {e} but the draft doesn't cite it"
        if req["phrase"].lower() not in low:
            return False, f"the draft doesn't give the answer from {e}: \"{req['phrase']}\""
        return True, ""
    if "forbid" not in req:
        if sources or not NO_SOURCE.search(text):
            return False, "nothing in the archive answers this, but the draft answered anyway: " + text[:60]
    return True, ""


def label(req):
    return req["check"]
