"""
The call. Abdulaziz (CEO), Gareth (commercial manager) and Munira (head of planning)
answer only what you ask.

    python3 recipes.py 23 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 23".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "23"
COMPANY = "Bina Contracting"
TAGLINE = "We build what we promise."
OPENING = ("Forty-odd projects across Riyadh. I want to ask an AI 'how are my projects doing' and get "
           "an answer. We have fifteen years of data. Just use our data. How soon can I have it?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
ABDULAZIZ = [
    ("Who owns the data? Everyone. IT has the servers.",
     ["no-owner"],
     lambda t: has(t, r"who owns|owner|responsible for (the )?data|who (maintains|keeps)")),
    ("Depends who you ask. The last board pack had three different counts. Gareth said one, Munira "
     "another, the site report a third. Embarrassing.",
     ["board-counts"],
     lambda t: has(t, r"how many (live )?projects|project count|number of projects|how many (are|do you)")),
    ("I find out from the client. They call me before my own people do. That's what I want to stop.",
     ["real-goal"],
     lambda t: has(t, r"late|delay|what happens (today|when|if)|why|goal|pain|problem with|worst")),
    ("Gareth has the money side, Munira has the programme. Ask them.",
     [],
     lambda t: has(t, r"erp|finance|contract|invoice|schedule|planning|progress|percent|site|data|files?|lists?")),
    ("How are my projects doing. That's the question. The rest is detail.",
     [],
     lambda t: has(t, r"what (do|would) you (want|ask)|questions?|use it for")),
]

GARETH = [
    ("Retention means finished. We've handed over and we're waiting for the last five percent from "
     "the client. Not live. Don't count them.",
     ["retention"],
     lambda t: has(t, r"retention|closed|handed over|status")),
    ("The ERP. If it isn't Active in the ERP, it isn't a project. The site sheet has tenders on it "
     "we haven't even won.",
     ["erp-is-the-list"],
     lambda t: has(t, r"which list|what counts|live project|real project|decides|source of truth|which (one|file) is right|tenders?")),
    ("Contract value is mine. Every variation goes through me into the ERP, the same week it's signed.",
     ["contract-owner"],
     lambda t: has(t, r"contract value|contract sum|variations?|who keeps the contract|contract")),
    ("Finance closes the month and exports the ERP on the third. Invoicing is Mona's team, the "
     "finance controller. It changes once a month.",
     ["month-end"],
     lambda t: has(t, r"invoic|billing|billed|paid|month.?end|export")),
    ("Percent complete? Munira. I only care what's certified.",
     [],
     lambda t: has(t, r"percent|progress|complete|schedule|forecast|finish")),
    ("The site tracker is Waleed's people. Ask Munira how it's used.",
     [],
     lambda t: has(t, r"site|manpower|tracker")),
]

MUNIRA = [
    ("The consultant's certified figure. It's in my schedule, updated monthly when the certificate "
     "comes in, and so is the forecast finish. The site tracker's numbers run ahead. Always.",
     ["certified"],
     lambda t: has(t, r"percent|% |progress|complete|certif|which .{0,20}(real|right|true)|forecast|finish date")),
    ("Waleed's site managers. Every Thursday. It's the only place that says who's running a site and "
     "how many men are on it.",
     ["site-tracker"],
     lambda t: has(t, r"site tracker|who fills|manpower|site managers?|how many men|labou?r|crew")),
    ("No. My schedule drops the BC-. The site engineers type the job number however they like: "
     "BC2291, bc 2291, just 2291.",
     ["code-formats"],
     lambda t: has(t, r"codes?|job (no|number)|project (id|number)|same way|match|join|format")),
    ("Late. New contracts take a few weeks to reach my schedule. Nobody tells me when Gareth signs one.",
     ["new-projects"],
     lambda t: has(t, r"new (contract|project)|onto (your|the) schedule|how does .{0,30}(get|reach)|signed")),
    ("Gareth knows the money. I don't touch the ERP.",
     [],
     lambda t: has(t, r"erp|contract|invoic|retention|money")),
    ("The schedule has a project manager column. Half of them have left. Don't use it.",
     [],
     lambda t: has(t, r"\bpm\b|project manager|columns?")),
]

PEOPLE = {
    "abdulaziz": {"name": "Abdulaziz", "role": "the CEO", "lines": ABDULAZIZ,
                  "busy": ["Gareth and Munira know the details.",
                           "I have a site visit in an hour. What do you need from me?"]},
    "gareth": {"name": "Gareth", "role": "commercial manager", "lines": GARETH,
              "busy": ["Be specific. Which numbers?", "I'm not sure what you're asking."],
              "nudge": "I know the ERP: what a live project is, what retention means, contract values and invoicing. Ask."},
    "munira": {"name": "Munira", "role": "head of planning", "lines": MUNIRA,
              "busy": ["Can you ask that more precisely?", "Which file are you asking about?"],
              "nudge": ("I know the schedule, which progress figure counts, the site tracker, how project codes "
                        "are written, and how new contracts reach me.")},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("abdulaziz", "While you're in there, can it forecast which projects will lose money? Machine learning."),
    8: ("abdulaziz", "And connect the site cameras, so I can see progress myself."),
}

answer, main = fde_call.make(globals())
