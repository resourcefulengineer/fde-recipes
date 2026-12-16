"""
The call. Majid (chief executive) and Shazia (customer care manager) answer only what you
ask.

    python3 recipes.py 12 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 12".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "12"
COMPANY = "Sila Connect"
TAGLINE = "Always on."
OPENING = ("We resell broadband and mobile in Kuwait. Ten years of support tickets, four thousand of them. "
           "I want AI to tell me what customers actually complain about, so I know what to fix next year. "
           "What do you need from me?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
SHAZIA = [
    ("Fibre came in 2021. It never made it into the dropdown, so agents type it however they "
     "like, or pick Other.",
     ["fibre-new"],
     lambda t: has(t, r"fib(er|re)|changed over|new (categor|product|service)s?|dropdown|list of categor|added")),
    ("Yes. When a call drops, the customer rings back and gets a new ticket from whoever "
     "answers. Same customer, same day, same problem: one complaint, two tickets.",
     ["duplicates"],
     lambda t: has(t, r"duplicat|more than one ticket|same (customer|complaint|problem)|call(s)? back|ring(s)? back|"
                   r"twice|double count|counted (twice|once)")),
    ("Some agents put Other for everything and write the real problem in the description. "
     "Lazy, but the description is usually good.",
     ["other-bucket"],
     lambda t: has(t, r"\bother\b|catch.?all|general|misc|uncategori|description|notes?\b")),
    ("Half my team write in Arabic. Categories and notes.",
     ["arabic"],
     lambda t: has(t, r"language|arabic|english|bilingual|عربي")),
    ("It's free text. Forty agents over ten years, each with their own spelling. Biling, "
     "Billng, rooter. Nobody ever cleaned it.",
     ["spellings"],
     lambda t: has(t, r"categor|free.?text|spell|typo|how (do|did) (agents|they) (fill|choose|pick|log|enter)|consisten|messy|clean")),
    ("Forty agents since 2016. About fifteen now.",
     [],
     lambda t: has(t, r"how many|agents|team|staff")),
    ("One export from the ticket system. tickets.csv. And the old analyst's mapping file.",
     [],
     lambda t: has(t, r"data|export|csv|files?\b|system|mapping")),
    ("Ask Majid. He decides what we fix.",
     [],
     lambda t: has(t, r"budget|decid|board|priorit|period|year")),
    ("Hi. The queue's quiet for once. Go ahead.",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

MAJID = [
    ("I'm deciding what to fix next year. So what they complain about now, not in 2017. We "
     "switched off the DSL network in 2022.",
     ["recent-window"],
     lambda t: has(t, r"decision|decide|what (period|time|years?)|which (period|years?)|how far back|"
                   r"recent|\bnow\b|last (year|12|twelve)|time ?frame|date range|all ten|whole history|dsl")),
    ("Every quarter the board asks. The slide says billing is the top complaint, so last year we "
     "hired two more billing agents. Churn didn't move.",
     ["goal"],
     lambda t: has(t, r"why|goal|trying to|do nothing|nothing changes|pain|what (do|would) you (want|need)|slide")),
    ("Shazia's team. The analyst who wrote the script left in 2020.",
     ["owner"],
     lambda t: has(t, r"after (you|we)|maintain|owner|owns|hand ?over|who (runs|will run|looks after|keeps)|support")),
    ("A list I can take to the board and act on. Five things, in order.",
     [],
     lambda t: has(t, r"success|metric|measure|kpi|good look|output|deliver")),
    ("Shazia knows the tickets. Ask her.",
     [],
     lambda t: has(t, r"ticket|categor|agent|language|arabic|other")),
]

PEOPLE = {
    "majid": {"name": "Majid", "role": "the chief executive", "lines": MAJID,
              "busy": ["Shazia has the details.", "I have the board on Thursday. What do you need from me?"]},
    "shazia": {"name": "Shazia", "role": "customer care manager", "lines": SHAZIA,
               "busy": ["Can you be more specific?", "Which part, the tickets or the agents?"],
               "nudge": ("I can tell you how agents fill in tickets, what language they use, what goes under "
                         "Other, what changed over the years, and when one complaint becomes two tickets.")},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("majid", "While you're in there, can it predict which customers are about to leave us?"),
    8: ("majid", "And have it answer the tickets automatically. Half of them are the same question."),
}

answer, main = fde_call.make(globals())
