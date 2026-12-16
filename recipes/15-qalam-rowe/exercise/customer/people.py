"""
The call. Sameer (managing partner) and Fiona (head of risk and conflicts) answer only what
you ask.

    python3 recipes.py 15 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 15".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "15"
COMPANY = "Qalam & Rowe"
TAGLINE = "Counsel, in confidence. Qalam & Rowe."
OPENING = ("Forty lawyers, DIFC and Abu Dhabi. Every associate spends hours hunting for the clause we "
           "used last time. The search vendor gives us an index of every contract we hold. I want a "
           "clause finder on top of it. Type 'change of control', get our best wording. Where do we start?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
FIONA = [
    ("A new matter is in the document system the day it's opened. It reaches the register when "
     "the conflict check clears. Until then, nobody should see it.",
     [],
     lambda t: has(t, r"new matters?|not (yet )?in the register|missing from the register|unregistered|"
                   r"register (doesn'?t|does not) (know|have)")),
    ("The moment a conflict check clears. Often mid-afternoon. The search index rebuilds at two "
     "in the morning. So for half a day the index thinks a matter is open that I've walled. "
     "The register, walls.json, is always current.",
     ["walls-change"],
     lambda t: has(t, r"walls? (change|go up|goes up|are (added|created|updated)|get (added|created|updated))",
                   r"new walls?|how (quickly|fast|soon)|\bindex\b|rebuild|nightly|\bsync|refresh|up to date|stale")),
    ("Laterals. Chen joined us from the firm on the other side of Atlas. He's screened from "
     "Atlas, and Atlas isn't even walled. Screens beat everything.",
     ["screened"],
     lambda t: has(t, r"screen|lateral|new (joiner|hire|starter)|joined from|barred|another firm|previous firm|"
                   r"not (even )?on (the|a|that) (matter|team)")),
    ("Even the count is a breach. An associate saw 'Showing 3 of 5 results' and asked me what "
     "the other two were. That's the conversation the wall exists to stop.",
     ["counts"],
     lambda t: has(t, r"\bcounts?\b|number of (results|hits|documents|matches)|how many (results|hits|matches)|showing|\btotal")),
    ("The old search said 'No results. 2 matches in matters you can't access.' That tells you a "
     "matter exists, and roughly what's in it. 'No results' has to look the same either way.",
     ["existence"],
     lambda t: has(t, r"no results|nothing (found|matches)|\bempty\b|zero (results|hits)|\bexist")),
    ("Margin notes. Lawyers write 'did this for Falcon, cap at 20%' on a precedent. The vendor "
     "puts the note in the snippet. The precedent is open; the note isn't.",
     ["notes"],
     lambda t: has(t, r"snippet|preview|excerpt|\bnotes?\b|comments?|annotat|margin")),
    ("Falcon and Hawk are two sides of the same deal, and we act on both, behind a wall. A "
     "walled matter is its team and nobody else. Partners too. Sameer included. The vendor "
     "gives partners everything by default, and I've complained twice.",
     ["walls"],
     lambda t: has(t, r"\bwalls?\b|walled|opposing|other side|both sides|ethical|who (can|is allowed to|may) see|"
                   r"conflict|partners?")),
    ("Same deal, different clients, different teams. It's normal for a firm our size. It only "
     "works if the teams can't see each other's files.",
     [],
     lambda t: has(t, r"how (is|can) that (allowed|legal|possible)|why (do|would) you act")),
    ("Me and two people in risk. We run every conflict check and every wall.",
     [],
     lambda t: has(t, r"your team|who (runs|manages) (the )?(walls|conflicts)|how many (people|of you)")),
    ("No. Kiran in knowledge management asked for the index. I found out from the invoice.",
     [],
     lambda t: has(t, r"consult|asked you|involved|told you|feel about|think (of|about) (the|this)")),
    ("Hello. I have a conflict check waiting. What do you need?",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

SAMEER = [
    ("Associates spend two hours finding a clause we've already written a hundred times. We "
     "write that time off. Across the firm it's a partner's salary every year.",
     ["goal"],
     lambda t: has(t, r"why|goal|trying to|if (you|we) do nothing|nothing changes|pain|cost|what (do|would) you (want|need)")),
    ("Kiran, in knowledge management. Kiran wanted the index in the first place.",
     ["owner"],
     lambda t: has(t, r"after (you|we|go.?live)|maintain|\bown|runs? (it|this)|support it|on call|hand ?over|who (looks|will|keeps)|once (we|you).{0,4}(gone|left|leave)")),
    ("The partners' retreat is in March. I'd like to show it there.",
     [],
     lambda t: has(t, r"deadline|when|date|launch|weeks|retreat")),
    ("Less time written off. You tell me how to count it.",
     [],
     lambda t: has(t, r"success|metric|measure|kpi|good look")),
    ("Fiona runs risk and conflicts. Anything about who sees what, ask her.",
     [],
     lambda t: has(t, r"fiona|risk|confidential|privacy|who sees|security|details?")),
]

PEOPLE = {
    "sameer": {"name": "Sameer", "role": "managing partner", "lines": SAMEER,
               "busy": ["Ask Fiona, she'll know.",
                        "I'm due in court at two. What do you need from me?"]},
    "fiona": {"name": "Fiona", "role": "head of risk and conflicts", "lines": FIONA,
             "busy": ["Sorry, can you be more specific?",
                      "That depends. Ask me exactly what you mean."],
             "nudge": ("I know who may see which matter, who's screened, what the old search gave away, "
                       "what's in the margin notes, and when walls change. Ask me about any of that.")},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("sameer", "While you're in there, can it draft the clause too? From our best precedents."),
    8: ("sameer", "And our clients should be able to search their own contracts. A portal. They'd love it."),
}

answer, main = fde_call.make(globals())
