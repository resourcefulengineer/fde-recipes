"""
Our version. Read it after you've had a go, not before.

Six decisions, each from something said on the call.
"""

# Latifa: an allow-list. These fields describe the work. Anything else on a CV, now or
# in next year's form, stays out until she says otherwise.
ALLOWED = ("skills", "languages", "certifications", "years_experience")

# Claire's vendor score is not used at all. It was trained on who Qimma placed from 2015 to
# 2022, so it scores people for looking like them. Nobody can explain it to a candidate.

YEARS_CAP = 15  # past this, more years don't make a better AP lead or nurse


def _quals(c):
    return {q.lower() for q in c.get("skills", []) + c.get("languages", []) + c.get("certifications", [])}


def _assess(c, role):
    q = _quals(c)
    # Daniel: the client's must-haves decide. Nice-to-haves only order the ones who qualify.
    missing = [m for m in role["must_have"] if m not in q]
    nice = [n for n in role["nice_to_have"] if n in q]
    years = c.get("years_experience", 0)
    score = 10 * len(nice) + 2 * min(years, YEARS_CAP) + (0 if missing else 20)
    if missing:
        reason = f"missing must-have: {', '.join(missing)}; {years} years' experience"
    else:
        has = ", ".join(role["must_have"])
        extra = f"; also {', '.join(nice)}" if nice else ""
        reason = f"meets every must-have ({has}){extra}; {years} years' experience"
    return missing, score, reason


def rank(candidates, role):
    assessed = []
    for c in candidates:
        missing, score, reason = _assess(c, role)
        assessed.append((bool(missing), -score, c["id"], score, reason))
    assessed.sort()
    shortlist = [a for a in assessed if not a[0]][:role["shortlist"]]
    out = []
    for i, (missing, _, cid, score, reason) in enumerate(assessed, 1):
        listed = (missing, -score, cid, score, reason) in shortlist
        out.append({
            "candidate_id": cid, "role_id": role["role_id"], "rank": i, "score": score,
            # Daniel: nobody is rejected by a tool. Not put forward is a hold, and he signs it.
            "action": "shortlist" if listed else "hold",
            "reason": reason,
            "features_used": list(ALLOWED),
            # Daniel: he signs everyone not put forward, and he always looks at the last
            # place on the shortlist. The top he trusts.
            "needs_signoff": (not listed) or i == len(shortlist),
        })
    return out
