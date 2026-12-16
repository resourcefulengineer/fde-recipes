"""
Our version. Read it after you've had a go, not before.

Five decisions, each from something Deepa said on the call. The big one: the summariser
never decides what's open. We keep that ourselves, and only hand it the notes.
"""
import re

ID = re.compile(r"\b(?:GSE|SR|OPS|PBB)-\d+\b")
LINE = re.compile(r"^\[(\d{4})\]\s*\[([A-Z]+)\]\s*(.*)$")
CLOSED = re.compile(r"\b(fixed|closed|resolved|back in service|repaired|serviceable|replaced|cleared)\b", re.I)
REOPENED = re.compile(r"\b(again|re-?opened|back u/s|failed again)\b", re.I)
# Decision 3: Deepa's list, not the log tool's tag. Half of these get logged as OPS.
SAFETY_WORDS = re.compile(r"\b(fuel|fod|injur\w*|near miss|smoke|fire|spill)\b", re.I)
SIGNED_OFF = re.compile(r"signed off by [A-Z][a-z]+", re.I)


def _which(text, equipment):
    m = ID.search(text)
    if m:
        return m.group()
    # Decision 2: people write the kit, not the ticket number.
    low = text.lower()
    for item, names in equipment.items():
        if any(re.search(rf"\b{re.escape(n.lower())}\b", low) for n in names):
            return item
    return None


def handover(state, shift, summarise, equipment):
    # Decision 1: state is ours, structured. Last shift's prose is never re-read.
    items = {k: dict(v) for k, v in state.get("items", {}).items()}
    notes = []
    for raw in shift["lines"]:
        m = LINE.match(raw.strip())
        if not m:
            continue
        _, tag, text = m.groups()
        if tag == "NOTE":
            notes.append(raw)  # Decision 5: notes live one shift unless someone repeats them
            continue
        item = _which(text, equipment)
        if item is None:
            continue
        safety = tag == "SAFETY" or item.startswith("SR-") or bool(SAFETY_WORDS.search(text)) \
            or items.get(item, {}).get("safety", False)
        if item in items and REOPENED.search(text):
            items[item].update(reopened=shift["name"])
        elif item in items and CLOSED.search(text):
            # Decision 4: a safety item closes with a duty manager's name on it, nothing less.
            if not items[item]["safety"] or SIGNED_OFF.search(text):
                del items[item]
        elif item not in items and REOPENED.search(text) and state.get("closed", {}).get(item):
            items[item] = {**state["closed"][item], "reopened": shift["name"]}
        elif item not in items and not CLOSED.search(text):
            desc = ID.sub("", text).strip(" ,")
            items[item] = {"text": desc, "since": shift["name"], "safety": safety}
        elif item in items:
            items[item]["safety"] = safety
    closed = dict(state.get("closed", {}))
    for k, v in state.get("items", {}).items():
        if k not in items:
            closed[k] = v
    lines = []
    for k, v in sorted(items.items(), key=lambda kv: not kv[1]["safety"]):
        age = f"since {v['since']}" + (f", reopened {v['reopened']}" if v.get("reopened") else "")
        lines.append(f"{'SAFETY ' if v['safety'] else ''}{k} {v['text']} ({age})")
    # The summariser is fine for notes, given only this shift's.
    lines += ["NOTE " + n[len("Note: "):] for n in summarise("\n".join(notes))]
    return {"items": items, "closed": closed}, lines
