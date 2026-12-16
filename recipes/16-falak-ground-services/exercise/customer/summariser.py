"""
Falak Ground Services: the handover summariser.

This is the CUSTOMER'S tool, a model the operations team already uses. Don't edit it.
You call it with text, it gives back handover lines:

    summarise(text) -> list of lines

It's offline and the same every time. It behaves the way a model behaves on this job,
which means:

  - it believes the text you hand it. Give it last shift's handover and it carries
    everything forward, including things that were dealt with
  - it only knows an item is closed if the closing line names the item's number
  - "cleaned up" and "cleared" sound closed to it
  - it decides "minor", "slight", "small" and "spotted" aren't worth a duty manager's time
  - it has no idea when something happened. Everything is "this shift"
  - it has a limited context. Past twenty lines in, it drops the oldest

Give it less, and the right things, and it does better.
"""
import re

ID = re.compile(r"\b(?:GSE|SR|OPS|PBB)-\d+\b")
CLOSED = re.compile(r"\b(fixed|closed|resolved|back in service|repaired|cleaned up|cleared|serviceable)\b", re.I)
MINOR = re.compile(r"\b(minor|slight|small|spotted)\b", re.I)
PREFIX = re.compile(r"^(\[\d{4}\]\s*)?(\[[A-Z]+\]\s*)?(SAFETY:\s*|This shift:\s*|Note:\s*)?")
LIMIT = 20


def summarise(text):
    lines = [l.strip() for l in text.splitlines() if l.strip()][-LIMIT:]
    items, safety, notes = {}, set(), []
    for line in lines:
        body = PREFIX.sub("", line)
        if "[NOTE]" in line or line.startswith("Note:"):
            if body not in notes:
                notes.append(body)
            continue
        m = ID.search(line)
        if not m:
            continue  # no number, no idea which item it means
        if CLOSED.search(line):
            items.pop(m.group(), None)
            continue
        if MINOR.search(line):
            continue
        items.setdefault(m.group(), body)
        if "[SAFETY]" in line or line.startswith("SAFETY:"):
            safety.add(m.group())
    out = [("SAFETY: " if k in safety else "This shift: ") + v for k, v in items.items()]
    return out + ["Note: " + n for n in notes]
