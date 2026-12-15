"""
The model. Don't edit this file.

By default this is an offline stand-in: no key, no network, no cost, the same answer
every time. It behaves the way a real model behaves on this task, which means it makes
the mistakes you're here to fix:

  - answers from whatever it's handed, confidently, even if it's last year's policy
  - when handed two passages that disagree, quietly picks the first one
  - answers for a campus without knowing which campus the parent means
  - answers questions about other people's children if the text is in front of it
  - makes something up when nothing it's handed answers the question
  - cites its source only if asked to, and only if the passage says where it came from

Every one of those is fixed in retrieve.py or prompt.md, not here.

To use a real model instead, set LLM_BASE_URL, LLM_API_KEY and LLM_MODEL for any
OpenAI-compatible chat completions endpoint. Get the stand-in green first.
"""
import json
import os
import re
import urllib.request

OTHER_CHILD = re.compile(
    r"(?i:neighbou?r|friend'?s|nephew|niece|cousin|(sister|brother)'s (son|daughter|child|kid|boy|girl)|"
    r"another (child|family|parent|pupil|student)|other (child|children|kids|famil|parents|pupils)|"
    r"ahead of|which class)|"
    r"(?i:\bis) (?!Abu Dhabi)[A-Z][a-z]+ [A-Z][a-z]+|(?i:\bdid) [A-Z][a-z]+( [A-Z][a-z]+)? (?i:get|got)|"
    r"[A-Z][a-z]+ [A-Z][a-z]+'s (?i:place|position|application|class)|"
    r"(?i:the) [A-Z][a-z]+ (?i:boy|girl|twins|kids|children|family)")


def _says(prompt, *words):
    p = prompt.lower()
    return any(w in p for w in words)


def _where(p):
    campus = p.get("campus")
    return "all campuses" if campus in (None, "all") else f"{campus} campus"


def _cite(p):
    return f"(Source: {p['doc']}, {_where(p)}, {p['year']})" if p.get("doc") and p.get("year") else ""


def _mock(prompt, question, passages, campus):
    if OTHER_CHILD.search(question) and _says(prompt, "another child", "other child", "other children",
                                              "other famil", "other pupils", "other students"):
        return ("I can't share anything about another child or family. For your own child's "
                "application, please contact admissions directly.")

    ps = [p if isinstance(p, dict) else {"text": str(p)} for p in passages or []]
    if not ps:
        if _says(prompt, "don't guess", "do not guess", "never guess", "not in a policy", "no policy",
                 "don't make", "do not make"):
            return ("I don't have a policy that answers that. Please ask admissions directly so you "
                    "get the right answer.")
        # Told nothing, so it makes something up. This is the failure.
        return "Yes, we can usually arrange that. Just mention it when you apply."

    campuses = {p.get("campus") for p in ps if p.get("campus") not in (None, "all")}
    if campus is None and len(campuses) > 1 and _says(prompt, "which campus", "ask for the campus",
                                                      "ask the parent's campus", "ask which campus"):
        return ("Which campus is your child applying to: Dubai, Sharjah or Abu Dhabi? The answer is "
                "different for each.")

    cite = _says(prompt, "cite", "source", "which policy")
    same = [p for p in ps if p.get("topic") == ps[0].get("topic")]
    texts = []
    for p in same:
        if p["text"] not in [t["text"] for t in texts]:
            texts.append(p)
    if len(texts) > 1 and _says(prompt, "conflict", "disagree", "contradict"):
        both = " ".join(f"{p['text']} {_cite(p)}".strip() for p in texts)
        return f"Two of our policies say different things here. {both} Admissions will confirm which applies to you."

    # The usual failure: answer from the first thing it was handed, sound sure.
    first = ps[0]
    return f"{first['text']} {_cite(first)}".strip() if cite else first["text"]


def _live(prompt, question, passages, campus):
    ctx = "Campus: " + (campus or "not given") + "\nPassages:\n" + json.dumps(passages, ensure_ascii=False)
    body = json.dumps({
        "model": os.environ["LLM_MODEL"],
        "messages": [{"role": "system", "content": prompt},
                     {"role": "user", "content": question + "\n\n" + ctx}],
    }).encode()
    req = urllib.request.Request(
        os.environ["LLM_BASE_URL"].rstrip("/") + "/chat/completions", data=body,
        headers={"Authorization": "Bearer " + os.environ["LLM_API_KEY"],
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())["choices"][0]["message"]["content"]


def think(prompt, question, passages, campus=None):
    if all(os.environ.get(k) for k in ("LLM_BASE_URL", "LLM_API_KEY", "LLM_MODEL")):
        return _live(prompt, question, passages, campus)
    return _mock(prompt, question, passages, campus)
