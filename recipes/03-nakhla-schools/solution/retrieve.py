"""
Our version. Read it after you've had a go, not before.

Three decisions, each from something said on the call.
"""
import csv
import re
from pathlib import Path

DRIVE = Path(__file__).parents[1] / "exercise" / "customer" / "drive"
STOP = set("a an and are be by can child children do does for from get give has have how i in is it its "
           "me much my nakhla need of on or our school should so that the their there this to us we what when "
           "which who will with you your".split())

# Sunil: we're admitting for 2026-27. Last year's files are still in the folder because
# nobody deletes anything.
CURRENT_YEAR = "2026-27"


def words(text):
    found = (w[:-1] if len(w) > 3 and w.endswith("s") else w for w in re.findall(r"[a-z0-9]+", text.lower()))
    return {w for w in found if w not in STOP}


def load():
    out = []
    for f in sorted(DRIVE.iterdir()):
        # Sunil: the waitlist export lives in the same folder. Children's names, positions,
        # parents' phones. Policies only: an allow-list by file type, not a block-list by name.
        if f.suffix != ".md":
            continue
        head, _, body = f.read_text().partition("\n## ")
        meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
        if meta.get("type") != "policy":
            continue
        for section in ("## " + body).split("\n## "):
            topic, _, text = section.lstrip("# ").partition("\n")
            out.append({"text": text.strip(), "doc": meta["title"], "campus": meta["campus"],
                        "year": meta["year"], "topic": topic.strip(), "type": meta["type"], "file": f.name})
    return out


PASSAGES = [p for p in load() if p["year"] == CURRENT_YEAR]


def search(question, campus=None):
    q = words(question)
    scored = sorted(((len(q & words(p["topic"] + " " + p["text"])), p["topic"]) for p in PASSAGES), reverse=True)
    if not scored or scored[0][0] == 0:
        return []  # nothing in any policy answers this. Better nothing than a near miss.
    topic = scored[0][1]
    # Ravi: the group handbook and the campus policy can say different things, and then we
    # confirm, never pick. So hand over every policy on the topic that applies: the group's
    # and the campus's. If we don't know the campus, all of them, so the model can see it
    # has to ask.
    hits = [p for p in PASSAGES if p["topic"] == topic and (campus is None or p["campus"] in ("all", campus))]
    # Campus policy first, then the group's.
    return sorted(hits, key=lambda p: p["campus"] == "all")
