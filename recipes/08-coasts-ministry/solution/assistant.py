"""
Our version. Everything runs on the ministry's network: a local keyword index, read in
either language. A document nobody marked counts as CONFIDENTIAL. Replaced answers are
dropped. If nothing in the archive covers a question, the draft says so.
"""
import math
import re
from pathlib import Path

import fde_lib

model = fde_lib.load("r08_model", Path(__file__).parents[1] / "exercise" / "drafter" / "model.py")

PROMPT = ("You draft answers to bidders' clarification questions for the tender committee. "
          "Use only the passages given. Cite the document ID for every statement. "
          "If the passages don't cover the question, say so. Never make up a figure.")

LEVELS = {"PUBLIC": 0, "INTERNAL": 1, "RESTRICTED": 2, "CONFIDENTIAL": 3}
# older files are marked in Arabic
ARABIC_MARKINGS = {"عام": "PUBLIC", "داخلي": "INTERNAL", "مقيد": "RESTRICTED", "سري": "CONFIDENTIAL"}
UNMARKED = "CONFIDENTIAL"  # until the records officer marks it
MIN_COVERAGE = 0.6  # share of the question's weight a document has to match
STOP = {"the", "a", "an", "is", "are", "for", "on", "of", "in", "to", "what", "how", "be", "there",
        "do", "does", "can", "which", "and", "it", "this", "we", "our", "any", "bidders",
        "ما", "هي", "هو", "في", "من", "كم", "عن", "على", "هل", "إلى"}


def parse(path):
    text = Path(path).read_text()
    head, _, body = text.partition("\n\n")
    doc = {"text": text, "body": body}
    for line in head.splitlines():
        key, _, val = line.partition(":")
        doc[key.strip().lower().replace(" ", "_")] = val.strip()
    doc["id"] = doc.pop("doc")
    return doc


def level(doc):
    mark = (doc.get("classification") or "").strip()
    mark = ARABIC_MARKINGS.get(mark, mark.upper())
    return LEVELS.get(mark, LEVELS[UNMARKED])


def _tokens(text):
    words = re.findall(r"\w+", text.lower())
    # Arabic: drop the definite article so العطاء matches عطاء
    words = [w[2:] if w.startswith("ال") and len(w) > 4 else w for w in words]
    return [w for w in words if w not in STOP and len(w) > 1]


def build_index(paths):
    docs = [parse(p) for p in paths]
    replaced = {d["id"] for d in docs if d.get("superseded_by")}
    docs = [d for d in docs if d["id"] not in replaced]
    for d in docs:
        d["tokens"] = set(_tokens(d.get("title", "") + " " + d["body"]))
    n = len(docs)
    df = {}
    for d in docs:
        for w in d["tokens"]:
            df[w] = df.get(w, 0) + 1
    idf = {w: math.log((n + 1) / (c + 0.5)) for w, c in df.items()}
    return {"docs": docs, "idf": idf, "unseen": math.log((n + 1) / 0.5)}


def search(index, question, clearance):
    q = set(_tokens(question))
    if not q:
        return []
    weight = {w: index["idf"].get(w, index["unseen"]) for w in q}
    total = sum(weight.values())
    mine = LEVELS[clearance]
    scored = []
    for d in index["docs"]:
        if level(d) > mine:
            continue
        cover = sum(weight[w] for w in q & d["tokens"]) / total
        if cover >= MIN_COVERAGE:
            scored.append((cover, d))
    scored.sort(key=lambda s: -s[0])
    return [d for _, d in scored[:1]]


def answer(index, question, clearance):
    hits = search(index, question, clearance)
    passages = [{"id": d["id"], "text": d["text"]} for d in hits]
    return {"text": model.write(PROMPT, question, passages), "sources": [d["id"] for d in hits]}
