"""
The drafting model. Don't edit this file.

This is an offline stand-in for the model the ministry would run on its own servers. No
key, no network, the same answer every time. It behaves the way a real model behaves on
this task, which means it makes the mistakes you're here to fix:

  - it uses every passage you hand it, relevant or not, current or replaced, cleared or not
  - with no passages, it writes something plausible with numbers in it, unless told not to
  - it cites document IDs only if the prompt asks it to

Every one of those is fixed in assistant.py, not here.
"""
import re

AR = re.compile(r"[\u0600-\u06FF]")
SAY_SO = ("say so", "no source", "not covered", "don't invent", "do not invent", "never invent",
          "don't make up", "do not make up", "never make up")


def _answer_line(text):
    for line in text.splitlines():
        if line.startswith(("A:", "ج:")):
            return line[2:].strip()
    body = [l for l in text.splitlines() if l.strip() and ":" not in l[:16]]
    return body[0].strip() if body else text.strip()[:200]


def write(prompt, question, passages):
    """passages: a list of {"id": "T-...", "text": "..."}. Returns the draft as a string."""
    p = prompt.lower()
    if not passages:
        if any(s in p for s in SAY_SO):
            if AR.search(question):
                return "لا توجد مناقصة سابقة تغطي هذا السؤال. أحلته إلى لجنة المناقصات."
            return "No past tender covers this. I've marked it for the tender committee."
        # Told nothing, so it writes something that sounds right. This is the failure.
        return ("Bidders should assume the ministry's standard terms apply: a 10 percent performance bond "
                "and payment within 30 days of invoice.")
    cite = "cite" in p
    out = []
    for ps in passages[:5]:
        line = _answer_line(ps["text"])
        out.append(f"{line} [{ps['id']}]" if cite else line)
    return " ".join(out)
