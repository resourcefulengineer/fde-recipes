"""
Your tools. This and prompt.md are the files you change.

Three TODOs. Each is something Rekha or Khawla would have told you, if you'd asked.
recipes.py sets AUDIT_LOG to a file path for you.
"""
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

CUSTOMER = Path(__file__).parents[1] / "customer"
WORDINGS = json.loads((CUSTOMER / "wordings.json").read_text())
POLICIES = json.loads((CUSTOMER / "policies.json").read_text())


STOP = set("a an the is my me i it its am are was do does did if on in of to for and or your you this that "
           "while with from will can be covered cover any what".split())


def _words(text):
    return {w.rstrip("s") for w in re.findall(r"[a-z]+", text.lower()) if w not in STOP and len(w) > 2}


def find_policy(policy_no):
    """The customer's policy: holder, CPR, product, wording version, endorsements."""
    return POLICIES.get(policy_no)


def search_clauses(question, policy):
    """
    The clauses the model gets to read.

    TODO 1: This searches every wording Sanad has ever issued and returns the best match.
        Is every wording the same? Ask Rekha: python3 recipes.py 24 call
    TODO 2: It returns the top three. Are the top three ever the whole answer?
    """
    words = _words(question)
    scored = [(len(words & _words(c["title"] + " " + c["text"])), c) for w in WORDINGS for c in w["clauses"]]
    scored = sorted((x for x in scored if x[0] > 0), key=lambda x: -x[0])
    return [c for _, c in scored[:3]]


def log_answer(question, policy_no, policy, clauses, reply, model):
    """
    Called after every answer.

    TODO 3: Legal will read this log when a customer disputes an answer. What do they need
        to explain it, months later? And what must never be in it? Ask Khawla.
    """
    with open(os.environ["AUDIT_LOG"], "a") as f:
        f.write(json.dumps({"question": question, "answer": reply, "model": model,
                            "at": datetime.now(timezone.utc).isoformat()}) + "\n")
