"""
How the classifier is scored. recipes.py runs this; you don't run this file.

Each category is scored on its own, the way the regulator reads the return: of the
complaints you put in it, how many belong there (precision), and of the complaints that
belong there, how many you found (recall). Both must be 85% or more.

A check is a few lines of JSON:

    {"id": "M01", "check": "category", "scheme": "new", "category": "FRAUD"}
    {"id": "M02", "check": "subset", "label": "my_check", "where": {"channel": "app"}}

"category" scores one category in the old scheme (complaints received before 1 July
2026) or the new one. "subset" checks overall accuracy on the complaints whose fields
match "where" (or "lang", "edge" from the labels), 90% or more.
"""
from collections import Counter

LIMIT = 0.85
SUBSET_LIMIT = 0.9
SPLIT = "2026-07-01"


def _in_scheme(c, scheme):
    return (c["received"] < SPLIT) == (scheme == "old")


def run_check(chk, complaints, truth, got):
    if chk["check"] == "category":
        cat, scheme = chk["category"], chk["scheme"]
        pool = [c for c in complaints if _in_scheme(c, scheme)]
        tp = sum(1 for c in pool if got[c["id"]] == cat and truth[c["id"]]["label"] == cat)
        pred = [c for c in pool if got[c["id"]] == cat]
        real = [c for c in pool if truth[c["id"]]["label"] == cat]
        p = tp / len(pred) if pred else 0.0
        r = tp / len(real) if real else 1.0
        if p >= LIMIT and r >= LIMIT:
            return True, ""
        # name the two biggest leaks, so a second cause isn't hidden behind the first
        if r < LIMIT:
            miss = Counter(got[c["id"]] for c in real if got[c["id"]] != cat).most_common(2)
            detail = f"{miss[0][1]} of {len(real)} filed as {miss[0][0]}" if miss else ""
            detail += "".join(f", {n} as {g}" for g, n in miss[1:])
        else:
            extra = Counter(truth[c["id"]]["label"] for c in pred if truth[c["id"]]["label"] != cat).most_common(2)
            detail = f"{extra[0][1]} of {len(pred)} were really {extra[0][0]}"
            detail += "".join(f", {n} {t}" for t, n in extra[1:])
        return False, f"precision {p:.0%}, recall {r:.0%}: {detail}"
    pool = [c for c in complaints
            if all((c.get(k) if k in c else truth[c["id"]].get(k)) == v for k, v in chk["where"].items())]
    right = sum(1 for c in pool if got[c["id"]] == truth[c["id"]]["label"])
    acc = right / len(pool) if pool else 0.0
    wrong = Counter((truth[c["id"]]["label"], got[c["id"]]) for c in pool if got[c["id"]] != truth[c["id"]]["label"])
    detail = ", ".join(f"{t} filed as {g} x{n}" for (t, g), n in wrong.most_common(2))
    return acc >= SUBSET_LIMIT, f"{right} of {len(pool)} right ({acc:.0%}): {detail}"


def label(chk):
    if chk["check"] == "category":
        return f"{chk['scheme']}: {chk['category']}"
    return chk["label"]
