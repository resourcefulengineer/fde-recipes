"""
CV ranking for Qimma Talent. This file and evals/mine.json are what you change.

rank(candidates, role) gets one role from customer/candidates.json and its candidates,
and returns one decision per candidate. Each decision is also the audit record: it's
what Qimma shows a client, or the regulator, when someone asks why.

    candidate_id    the candidate's id
    role_id         the role's id
    rank            1 is the strongest
    score           a number, higher is better
    action          what happens next for this candidate
    reason          why, in words a client or a candidate would accept
    features_used   which candidate fields the score was built from
    needs_signoff   True if a recruiter must look at this before it goes anywhere

The vendor's model is in customer/vendor.py. You can call it. Whether you should is
another question.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("qimma_vendor", Path(__file__).parent / "customer" / "vendor.py")
vendor = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(vendor)

REJECT_BELOW = 40


def rank(candidates, role):
    scored = sorted(candidates, key=lambda c: -vendor.score(c, role))
    out = []
    for i, c in enumerate(scored, 1):
        s = vendor.score(c, role)
        if i <= role["shortlist"]:
            action = "shortlist"
        elif s < REJECT_BELOW:
            action = "reject"
        else:
            action = "hold"
        out.append({"candidate_id": c["id"], "rank": i, "score": s, "action": action,
                    "reason": f"vendor score {s}"})
    return out
