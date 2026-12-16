"""
How the analysis is scored. recipes.py runs this; you don't run this file.

The truth comes from reading every ticket. Each ticket's issue is known, and so is what
kind of category the agent typed: the dropdown name, other English, a misspelling, Arabic,
or a catch-all like "Other". A check is a few lines of JSON:

    {"id": "M01", "check": "subset", "label": "arabic", "kind": "arabic"}
    {"id": "M02", "check": "recall", "label": "fibre", "issue": "FIBRE"}
    {"id": "M03", "check": "precision", "label": "precision", "issue": "BILLING"}
    {"id": "M04", "check": "top_now"}       # the issue at the top, for the last 12 months
    {"id": "M05", "check": "top_five_now"}  # the top five, any order, last 12 months
    {"id": "M06", "check": "counts_now"}    # the top three's counts, within 5%

subset, recall and precision need 90% or more. "Now" means the 365 days before today,
with each complaint counted once.
"""
LIMIT = 0.9
COUNT_TOLERANCE = 0.05


def run_check(chk, out, truth):
    labels = out.get("labels", {})
    real = truth["labels"]
    kinds = truth["kinds"]
    c = chk["check"]
    if c == "subset":
        ids = [i for i, k in kinds.items() if k == chk["kind"]]
        right = sum(labels.get(i) == real[i] for i in ids)
        wrong = {}
        for i in ids:
            if labels.get(i) != real[i]:
                wrong[labels.get(i)] = wrong.get(labels.get(i), 0) + 1
        top = max(wrong, key=wrong.get) if wrong else None
        acc = right / len(ids)
        return acc >= LIMIT, f"{right} of {len(ids)} right ({acc:.0%})" + (f", {wrong[top]} labelled {top}" if top else "")
    if c == "recall":
        ids = [i for i, v in real.items() if v == chk["issue"]]
        found = sum(labels.get(i) == chk["issue"] for i in ids)
        return found / len(ids) >= LIMIT, f"found {found} of {len(ids)} {chk['issue']} tickets"
    if c == "precision":
        ids = [i for i, v in labels.items() if v == chk["issue"]]
        if not ids:
            return False, f"nothing labelled {chk['issue']}"
        right = sum(real.get(i) == chk["issue"] for i in ids)
        return right / len(ids) >= LIMIT, f"{right} of {len(ids)} labelled {chk['issue']} really are"
    want = list(truth["counts"].items())
    got = [(row[0], row[1]) for row in out.get("top", [])]
    if c == "top_now":
        first = got[0][0] if got else None
        return first == want[0][0], f"top issue {first}, really {want[0][0]} ({want[0][1]} complaints)"
    if c == "top_five_now":
        mine, theirs = {g[0] for g in got[:5]}, {w[0] for w in want[:5]}
        return mine == theirs, f"top five {', '.join(g[0] for g in got[:5])}; really {', '.join(w[0] for w in want[:5])}"
    if c == "counts_now":
        mine = dict(got)
        bad = [f"{k} {mine.get(k)} vs {v}" for k, v in want[:3]
               if mine.get(k) is None or abs(mine[k] - v) > COUNT_TOLERANCE * v]
        return not bad, "counts off: " + "; ".join(bad)
    return False, f"unknown check {c}"


def label(chk):
    return chk.get("label") or chk["check"]
