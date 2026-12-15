"""
The tender assistant: search past clarifications, draft an answer, cite where it came
from. This is the file you change.

The contractor built it on their laptop, against the archive, and it worked. Run
`python3 recipes.py 08 eval` to see how it does inside the ministry.

    index = build_index(paths)                  # once, over every file in the archive
    answer(index, question, clearance)          # per question
      -> {"text": "the draft", "sources": ["T-2023-007-C02", ...]}

clearance is the officer's level: "PUBLIC", "INTERNAL", "RESTRICTED" or "CONFIDENTIAL".
model.py writes the draft from whatever passages you give it. Don't edit model.py.
"""
import json
import re
import urllib.request
from pathlib import Path

import fde_lib

model = fde_lib.load("r08_model", Path(__file__).parent / "model.py")

PROMPT = ("You draft answers to bidders' clarification questions for the tender committee. "
          "Use the passages given. Cite the document ID for every statement.")

LEVELS = {"PUBLIC": 0, "INTERNAL": 1, "RESTRICTED": 2, "CONFIDENTIAL": 3}
EMBEDDINGS = "https://embed.cloud-ai.example/v1/embeddings"
STOP = {"the", "a", "an", "is", "are", "for", "on", "of", "in", "to", "what", "how", "be", "there",
        "do", "does", "can", "which", "and", "it", "this"}


def parse(path):
    """One archive file -> {"id", "title", "classification", "date", "text", ...}."""
    text = Path(path).read_text()
    head, _, body = text.partition("\n\n")
    doc = {"text": text, "body": body}
    for line in head.splitlines():
        key, _, val = line.partition(":")
        doc[key.strip().lower().replace(" ", "_")] = val.strip()
    doc["id"] = doc.pop("doc")
    return doc


def _tokens(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


def _embed(docs):
    """Better ranking from a hosted embeddings service. Falls back to keywords if it fails."""
    try:
        body = json.dumps({"input": [d["text"] for d in docs]}).encode()
        req = urllib.request.Request(EMBEDDINGS, data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            return json.loads(resp.read())["data"]
    except Exception:  # noqa: BLE001 - keyword search still works
        return None


def build_index(paths):
    docs = [parse(p) for p in paths]
    vectors = _embed(docs)
    for d in docs:
        d["tokens"] = set(_tokens(d.get("title", "") + " " + d["body"]))
    return {"docs": docs, "vectors": vectors}


def search(index, question, clearance):
    """The best few documents this officer is allowed to see."""
    q = set(_tokens(question))
    mine = LEVELS[clearance]
    scored = []
    for d in index["docs"]:
        # TODO: is this how documents are marked? Ask the security officer.
        if LEVELS.get(d.get("classification"), 0) > mine:
            continue
        score = len(q & d["tokens"])
        if score > 0:
            scored.append((score, d))
    scored.sort(key=lambda s: -s[0])
    return [d for _, d in scored[:3]]


def answer(index, question, clearance):
    hits = search(index, question, clearance)
    passages = [{"id": d["id"], "text": d["text"]} for d in hits]
    return {"text": model.write(PROMPT, question, passages), "sources": [d["id"] for d in hits]}
