"""
The call. Patrick (COO), Rekha (head of motor claims) and Khawla (legal counsel) answer
only what you ask.

    python3 recipes.py 24 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 24".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "24"
COMPANY = "Sanad Insurance"
TAGLINE = "Covered, clearly."
OPENING = ("We built an assistant that answers 'am I covered?' for our motor and home customers. "
           "It's ready. Legal won't let it go live. I need it live this quarter. Make legal happy.")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
PATRICK = [
    ("Rekha's team owns the wordings. The assistant? Nobody yet. IT built it with a vendor.",
     ["owner"],
     lambda t: has(t, r"\bown|after (you|we|go.?live)|maintain|runs? (it|this)|support it|hand ?over|"
                   r"once (we|you).{0,4}(gone|left|leave)")),
    ("In the demo it told a customer her flood damage was covered. It was, under the 2024 wording. "
     "She's on 2025. Khawla stopped everything that afternoon.",
     ["why-blocked"],
     lambda t: has(t, r"why (hasn.t|isn.t|not|did|has)|blocked|stopped|what happened|what went wrong|demo")),
    ("The call centre answers about nine hundred coverage questions a week. Six minutes each. That's "
     "the queue I want gone.",
     ["real-goal"],
     lambda t: has(t, r"what happens if|goal|cost|pain|volume|how many|success|number|measure|calls?")),
    ("Ask Rekha. She knows every clause by heart.",
     [],
     lambda t: has(t, r"wording|clause|exclusion|endorse|policy|version|cover")),
    ("Khawla's your problem, not me.",
     [],
     lambda t: has(t, r"legal|log|audit|regulat|explain|cpr|privacy")),
]

REKHA = [
    ("Endorsements on the schedule override the wording. A named young driver. A flood add-on. "
     "Always check the schedule.",
     ["endorsements"],
     lambda t: has(t, r"endorse|schedule|add.?on|named driver|override|change what")),
    ("The exclusions. Section five. The cover clause says yes, then an exclusion says no. Every "
     "dispute I see is someone who read the first half.",
     ["exclusions-decide"],
     lambda t: has(t, r"which part|decides?|exclusions?|disputes?|where .{0,20}answer|go wrong|mistakes?")),
    ("If it's not in the wording, it's not ours to answer. Premiums, billing, renewals: an agent. "
     "Never a guess.",
     ["no-clause-no-answer"],
     lambda t: has(t, r"doesn.t answer|not in the (wording|policy)|can.t answer|don.t know|no clause|"
                   r"premium|billing|out of scope|when it.s not")),
    ("No. Three motor wordings are in force: 2023, 2024 and 2025. A customer gets the wording they "
     "bought. They differ on windscreens, floods, and where you can drive.",
     ["three-wordings"],
     lambda t: has(t, r"same (policy|wording)|how many wordings|versions?|every customer|different (polic|wording)|which polic")),
    ("Customers ask 'am I covered' twenty ways. Windscreens, floods, their kids driving, Oman.",
     [],
     lambda t: has(t, r"what do customers ask|common|typical|kinds? of question")),
    ("Khawla decides what's defensible. I just know what the wording says.",
     [],
     lambda t: has(t, r"legal|log|audit|explain|cite|cpr")),
]

KHAWLA = [
    ("Question, the clauses it read, which wording version, the answer, and which model gave it. "
     "When. A dispute can come a year later. If I can't reconstruct it, I lose it.",
     ["explain-every-answer"],
     lambda t: has(t, r"dispute|next year|months later|reconstruct|explain (it|an answer)|audit|record|"
                   r"log (what|everything)|what (do|would) you need to")),
    ("CPR numbers. Never in full, not in any log. Last four digits if you must.",
     ["cpr-masked"],
     lambda t: has(t, r"never (be )?(stored|logged|kept)|must ?n.?t|privacy|personal|\bcpr\b|id number|sensitive|pii")),
    ("A clause. Every answer cites the clause it came from. If I can't point at a clause, I can't "
     "defend the answer, so it doesn't go out.",
     ["cite-everything"],
     lambda t: has(t, r"every answer|in (each|an) answer|cite|citation|source|defend|explainable|unexplain")),
    ("Retention is ten years for anything a customer relied on. Ask IT where it lives.",
     [],
     lambda t: has(t, r"how long|retention|keep (it|logs)")),
    ("Wordings are Rekha's.",
     [],
     lambda t: has(t, r"wording|clause|exclusion|endorse|version")),
]

PEOPLE = {
    "patrick": {"name": "Patrick", "role": "the COO", "lines": PATRICK,
               "busy": ["Rekha and Khawla have the details.",
                        "I've got the board on Thursday. What do you need from me?"]},
    "rekha": {"name": "Rekha", "role": "head of motor claims", "lines": REKHA,
               "busy": ["Which part of the policy?", "Be specific, there are a lot of clauses."],
               "nudge": ("I know the wordings in force, which part decides an answer, what endorsements do, and "
                         "what isn't ours to answer. Ask.")},
    "khawla": {"name": "Khawla", "role": "legal counsel", "lines": KHAWLA,
               "busy": ["What exactly are you asking me?", "I need a precise question."],
               "nudge": "I can tell you what every answer needs, what I need when a customer disputes one, and what must never be stored."},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("patrick", "While you're in there, can it approve the small claims too? Under BHD 200."),
    8: ("patrick", "And quote renewal prices. Customers ask that all the time."),
}

answer, main = fde_call.make(globals())
