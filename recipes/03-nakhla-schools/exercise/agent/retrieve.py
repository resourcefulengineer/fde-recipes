"""
Retrieval. This, prompt.md and evals/mine.json are the files you change.

Sunil gave us read access to the admissions shared folder, customer/drive/. search()
decides which passages the model sees for a question. The model answers from them and
nothing else, so what you hand it is what parents hear.

A passage is a dict:

    {"text": "...", "doc": "Group Admissions Handbook", "campus": "all" or a campus,
     "year": "2026-27", "topic": "sibling discount", "type": "policy", "file": "..."}

Two TODOs. Each one is something someone at Nakhla would have told you, if you'd asked.
"""
import csv
import re
from pathlib import Path

DRIVE = Path(__file__).parents[1] / "customer" / "drive"
STOP = set("a an and are be by can child children do does for from get give has have how i in is it its "
           "me much my nakhla need of on or our school should so that the their there this to us we what when "
           "which who will with you your".split())


def words(text):
    found = (w[:-1] if len(w) > 3 and w.endswith("s") else w for w in re.findall(r"[a-z0-9]+", text.lower()))
    return {w for w in found if w not in STOP}


def load():
    """Every passage in the folder: one per section of a policy, one per row of a spreadsheet."""
    out = []
    for f in sorted(DRIVE.iterdir()):
        if f.suffix == ".md":
            head, _, body = f.read_text().partition("\n## ")
            meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
            for section in ("## " + body).split("\n## "):
                topic, _, text = section.lstrip("# ").partition("\n")
                out.append({"text": text.strip(), "doc": meta["title"], "campus": meta["campus"],
                            "year": meta["year"], "topic": topic.strip(), "type": meta["type"], "file": f.name})
        elif f.suffix == ".csv":
            with open(f, newline="") as fh:
                for row in csv.DictReader(fh):
                    text = "Waitlist: " + ", ".join(f"{k} {v}" for k, v in row.items() if v)
                    out.append({"text": text, "doc": f.stem, "campus": row.get("campus", "all"),
                                "year": "2026-27", "topic": "waitlist", "type": "export", "file": f.name})
    return out


PASSAGES = load()


def search(question, campus=None):
    """
    The passages the model should answer from.

    TODO 1: Which passages should a parent's answer ever come from? Look at everything in
        the folder before you decide. Ask Sunil: python3 recipes.py 03 call

    TODO 2: Right now this returns the single best keyword match. Policies differ by campus
        and by year, and sometimes by both. What does the model need to see to answer
        honestly? (It can only cite, ask, or flag what you give it.)
    """
    q = words(question)
    scored = [(len(q & words(p["topic"] + " " + p["text"])), i, p) for i, p in enumerate(PASSAGES)]
    scored = [s for s in scored if s[0] > 0]
    scored.sort(key=lambda s: (-s[0], s[1]))
    return [p for _, _, p in scored[:1]]
