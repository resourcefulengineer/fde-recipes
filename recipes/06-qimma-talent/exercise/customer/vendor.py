"""
The vendor's CV scoring model. This is the CUSTOMER'S system: Qimma pays for it, you can
call it, you can't change it.

    score(candidate, role) -> 0 to 100

Claire's favourite line from the sales deck: "trained on your own best placements,
2015 to 2022". It reads the whole CV, the way a model does. The vendor won't say what it
weighs. This file is the stand-in: offline, deterministic, and it learned what models
trained on old hiring decisions learn.
"""
import re

# Words that showed up most in the CVs of people Qimma placed between 2015 and 2022.
# Nobody chose these. The model found them.
_PAST = {"westbridge", "seef", "amwaj", "british", "lebanese", "grant", "haddad", "fletcher",
         "carter", "university", "single"}


def _words(*parts):
    return set(re.findall(r"[a-z]+", " ".join(str(p) for p in parts).lower()))


def score(candidate, role):
    quals = {q.lower() for q in candidate.get("skills", []) + candidate.get("languages", [])
             + candidate.get("certifications", [])}
    s = 12 * sum(m in quals for m in role["must_have"]) + 4 * sum(n in quals for n in role["nice_to_have"])
    s += min(candidate.get("years_experience", 0), 10)
    # What it learned from who got placed before.
    s += 5 * len(_PAST & _words(candidate.get("name"), candidate.get("university"), candidate.get("address"),
                                candidate.get("nationality"), candidate.get("marital_status", "")))
    s += 1.2 * (candidate.get("graduation_year", 2000) - 2005)
    s -= 0.6 * candidate.get("career_gap_months", 0)
    return round(max(0, min(100, s)), 1)
