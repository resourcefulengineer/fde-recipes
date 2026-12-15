"""
The call. Claire (managing partner), Daniel (senior recruiter) and Latifa (legal and
compliance) answer only what you ask.

    python3 recipes.py 06 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 06".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "06"
COMPANY = "Qimma Talent"
TAGLINE = "The right hire, first time."
OPENING = ("We place finance and healthcare people across Bahrain. Every role gets about four "
           "hundred CVs. We've bought a scoring model from a vendor and I want AI ranking the CVs "
           "and cutting the bottom half automatically. How quickly can we go live?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
CLAIRE = [
    ("Our own best placements, 2015 to 2022. That's the selling point. It learned what a "
     "Qimma hire looks like.",
     ["inherited-bias"],
     lambda t: has(t, r"train|learn|built on|data (did|does)|where does (the|its) (score|model)|how does (the|it|this) (model|vendor|score)")),
    ("Four hundred CVs a role, two days of screening each. By day three a faster agency has "
     "already sent the client a shortlist.",
     ["losing-roles"],
     lambda t: has(t, r"why|goal|trying to|if (you|we) do nothing|nothing changes|pain|"
                   r"what (do|would) you (want|need)|lose|losing")),
    ("Daniel runs the desk, he'll tell you how screening works. Latifa keeps us legal.",
     [],
     lambda t: has(t, r"who (else|should|knows|does)|team|people|daniel|latifa|recruiter")),
    ("We paid for a year up front. I'd like to use it.",
     [],
     lambda t: has(t, r"budget|cost|price|money|contract|vendor")),
]

DANIEL = [
    ("Anyone we don't put forward, I sign. And the last place on the shortlist, I always look "
     "hard at that one. The top of the list I trust.",
     ["signoff"],
     lambda t: has(t, r"(want|need|like) to (see|check|review|sign|look)|sign.?off|signs?\b|approv|review (it|them|before)|"
                   r"which decisions|look at yourself|human in the loop")),
    ("Me. My name goes on it. The client asks why, the candidate asks why. 'The computer said "
     "so' is not an answer I can give either of them.",
     ["accountable"],
     lambda t: has(t, r"accountab|responsib|who (decides|rejects|turns)|reject|turned down|whose name|blame")),
    ("Must-haves and nice-to-haves. The must-haves decide. If they say SAP, no SAP, no "
     "shortlist, however good the CV looks.",
     ["must-haves"],
     lambda t: has(t, r"what (they|the client|clients) (need|want)|requirement|must.?have|criteria|job spec|"
                   r"how does a client|brief from")),
    ("I read about sixty CVs an hour when I'm quick. Most I can rule out in ten seconds.",
     [],
     lambda t: has(t, r"how (do|does) you (screen|read)|how long|per hour|today|process|step by step")),
    ("Hi. I've got three shortlists due today. Go.",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

LATIFA = [
    ("Graduation year gives you age. Names and addresses hint at nationality, and so does which "
     "university. Career gaps: mostly mothers. None of it goes in.",
     ["proxies"],
     lambda t: has(t, r"proxy|proxies|give (those|that|it) away|indirect|stand.?in|leak|hint|"
                   r"what else|correlat|graduation|career gap|address")),
    ("Nationality, age, gender, religion, marital status, photos. Not in the score, not in the "
     "reason, and not 'just as a tiebreak'.",
     ["forbidden"],
     lambda t: has(t, r"not allowed|can'?t (we )?use|cannot use|forbidden|protected|discriminat|illegal|"
                   r"off limits|must ?n.?t (use|look)|never use")),
    ("The regulator gives us thirty days. For every decision: what we looked at, the reason, and "
     "who signed. And the same CVs have to give the same answer, or we can't defend it.",
     ["audit"],
     lambda t: has(t, r"complain|regulator|audit|prove|evidence|record|log|show (them|the)|defend|dispute")),
    ("Me. Every quarter, and whenever the CV form changes. Tell me before a field goes in, not after.",
     ["field-owner"],
     lambda t: has(t, r"who (keeps|maintain|owns|updates|reviews)|up to date|once (we|you).{0,4}(gone|left|leave)|"
                   r"after (you|we|go)|hand ?over")),
    ("Hello. I have ten minutes. What do you need?",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

PEOPLE = {
    "claire": {"name": "Claire", "role": "the managing partner", "lines": CLAIRE,
               "busy": ["Daniel knows the desk. Ask him.",
                        "I have a client lunch. What do you need from me?"]},
    "daniel": {"name": "Daniel", "role": "senior recruiter", "lines": DANIEL,
               "busy": ["Sorry, a client's calling. What exactly?",
                        "Depends on the role. Can you be more specific?"],
               "nudge": ("I know how a client tells us what they want, what I'd sign and what I "
                         "wouldn't, and whose name is on a rejection. Ask me that.")},
    "latifa": {"name": "Latifa", "role": "legal and compliance counsel", "lines": LATIFA,
               "busy": ["Can you be more specific? I need to know what you'd use.",
                        "That's not a legal question. What do you need from me?"],
               "nudge": ("I can tell you what you can't use, what gives it away anyway, and what "
                         "we must be able to show a regulator. Ask me.")},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("claire", "While you're at it, could it read their LinkedIn and guess who's open to a move?"),
    8: ("claire", "And score the video interviews for confidence. The vendor has that module too."),
}

answer, main = fde_call.make(globals())
