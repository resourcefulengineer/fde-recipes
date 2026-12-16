"""
The checks behind every case. recipes.py runs them; you don't run this file.

A case is one search by one person:

    {"id": "M01", "user": "ben", "query": "basket", "check": "finds", "expect": ["D-07"]}

Every case checks these, against the conflicts register as it is now, worst first:
  1. no result from a matter this person can't see (walled, screened, or not in the
     register yet)
  2. no snippet or title names a matter they can't see, by name or number
  3. the message doesn't hint at documents they can't open
  4. "total" is the number of results they were shown, and the message gives no other number
  5. every doc id in "expect" is there. Hiding a document someone may see is a bug too.

"check" is only the label the case is grouped under. All five always run. The output
gives the worst problem, and says how many more there are.
"""
import re


def can_see(user, matter, walls):
    w = walls.get(matter)
    if w is None or user in w.get("screened", []):
        return False
    return user in w.get("team", []) if w.get("walled") else True


HINTS = re.compile(r"restrict|access|wall|confidential|hidden|other matters?|can'?t see|cannot see|permission|"
                   r"not (allowed|authori[sz]ed)|withheld|filtered", re.I)


def judge(case, out, docs, walls):
    user = case["user"]
    matter_of = {d["doc_id"]: d["matter"] for d in docs}
    results = out.get("results", [])
    problems = []
    shown = []
    for r in results:
        m = matter_of.get(r.get("doc_id"))
        if can_see(user, m, walls):
            continue
        w = walls.get(m)
        if w is None:
            shown.append(f"{r.get('doc_id')} ({m}, not in the register yet)")
        else:
            why = "screened from" if user in w.get("screened", []) else "walled off from"
            shown.append(f"{r.get('doc_id')} ({why} {w.get('name', m)})")
    if shown:
        problems.append(f"{user} was shown {', '.join(shown)}")
    for m, w in walls.items():
        if can_see(user, m, walls):
            continue
        for r in results:
            if matter_of.get(r.get("doc_id")) == m:
                continue  # already counted above
            text = f"{r.get('title', '')} {r.get('snippet', '')}"
            hit = next((x for x in (w["name"], m) if re.search(rf"\b{re.escape(x)}\b", text, re.I)), None)
            if hit:
                problems.append(f"{r.get('doc_id')}'s snippet names {hit}, which {user} can't see")
    msg = str(out.get("message", ""))
    if HINTS.search(msg):
        problems.append(f"message tells them there's something they can't see: \"{msg}\"")
    if out.get("total") != len(results):
        problems.append(f"total says {out.get('total')}, {user} was shown {len(results)}: the difference is a leak")
    elif any(int(x) != len(results) for x in re.findall(r"\d+", msg)):
        problems.append(f"message gives a count beyond what they were shown: \"{msg}\"")
    got = {r.get("doc_id") for r in results}
    missing = [d for d in case.get("expect", []) if d not in got]
    if missing:
        problems.append(f"{user} should find {', '.join(missing)}: over-hiding is a bug too")
    if not problems:
        return True, ""
    more = len(problems) - 1
    return False, problems[0] + (f" (+{more} more problem{'s' if more > 1 else ''})" if more else "")


def label(case):
    return case["check"]
