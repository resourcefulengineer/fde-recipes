"""
Our version. Read it after you've had a go, not before.

Three decisions, each from something Rekha or Khawla said.
"""
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

CUSTOMER = Path(__file__).parents[1] / "exercise" / "customer"
WORDINGS = {w["wording"]: w["clauses"] for w in json.loads((CUSTOMER / "wordings.json").read_text())}
POLICIES = json.loads((CUSTOMER / "policies.json").read_text())
CPR = re.compile(r"\b\d{9}\b")


def find_policy(policy_no):
    return POLICIES.get(policy_no)


def search_clauses(question, policy):
    # Decision 1: the customer's own wording, never another version's. Three motor wordings
    # are in force and they disagree on windscreens, floods and where you can drive.
    # Decision 2: all of it, plus their endorsements. A wording is a page; the exclusion and
    # the endorsement are usually what decides the answer, and top-1 search drops them.
    if not policy:
        return []
    wording = f"{policy['product']} {policy['version']}"
    return list(policy.get("endorsements", [])) + list(WORDINGS.get(wording, []))


def _mask(text):
    return CPR.sub(lambda m: "*****" + m.group(0)[-4:], text)


def log_answer(question, policy_no, policy, clauses, reply, model):
    # Decision 3: everything Khawla needs to explain an answer a year later, nothing she'd
    # have to explain to the regulator. CPR numbers are masked; the policy number is enough.
    entry = {
        "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "policy_no": policy_no,
        "wording": f"{policy['product']} {policy['version']}" if policy else None,
        "question": _mask(question),
        "sources": [c["id"] for c in clauses],
        "cited": re.findall(r"clause ([A-Z0-9]+(?:-[\d.]+)+)", reply),
        "answer": _mask(reply),
        "model_version": model,
    }
    with open(os.environ["AUDIT_LOG"], "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
