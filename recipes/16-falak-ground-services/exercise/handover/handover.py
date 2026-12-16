"""
The shift handover. This is the file you change.

At the end of every shift, recipes.py calls handover() with that shift's log and gets back
the handover the next duty manager reads at the start of theirs:

    new_state, lines = handover(state, shift, summarise, equipment)

state      whatever you returned last shift ({} at the start of the week)
shift      {"name": "Mon day", "lines": ["[0615] [OPS] GSE-114 belt loader 4 ...", ...]}
summarise  the ops team's summariser (exercise/customer/summariser.py)
equipment  equipment.json: item number -> what people call it on the ramp

lines is the handover, one line per item. Deepa's format: safety items start with
"SAFETY", every open item shows its number and "since <shift>", notes are one line each.

Today it's what the ops team does: last handover plus this log, into the summariser.
Deepa would tell you why that isn't working: python3 recipes.py 16 call
"""


def handover(state, shift, summarise, equipment):
    text = state.get("last", "") + "\n" + "\n".join(shift["lines"])
    lines = summarise(text)
    return {"last": "\n".join(lines)}, lines
