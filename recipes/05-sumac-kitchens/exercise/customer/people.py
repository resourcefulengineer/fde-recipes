"""
The call. Richard (managing director), Joy (operations manager) and Ramesh (head chef)
answer only what you ask.

    python3 recipes.py 05 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 05".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "05"
COMPANY = "Sumac Kitchens"
TAGLINE = "Fresh off the grill since 2009."
OPENING = ("Six restaurants in Doha. Our reviews went from 4.5 to 4.1 this year. I want sentiment "
           "analysis on every review, so we know what people are unhappy about. An agency showed "
           "us a dashboard. Can you build that?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
RICHARD = [
    ("Slow service. Cold food. Nobody at the door. And it's always Thursday or Friday night, "
     "I read every one.",
     ["slow-nights"],
     lambda t: has(t, r"reviews? (say|said|mention|complain)|what do (the|they|people|customers|reviews)|"
                   r"what (are|is) (they|people|customers) (unhappy|complaining)|read (them|the reviews)|"
                   r"(bad|negative|one.star|1.star) reviews?|complain about")),
    ("Friday night is forty percent of our week. The new place across the road is at 4.6. "
     "Every bad Friday, some of those tables don't come back.",
     ["losing-fridays"],
     lambda t: has(t, r"why|goal|trying to|if (you|we) do nothing|nothing changes|pain|"
                   r"what (do|would) you (want|need)|lose|losing|matter")),
    ("Joy runs operations, she does the rotas. Ramesh runs the kitchen at the Corniche branch.",
     [],
     lambda t: has(t, r"who (else|should|knows|does|runs)|team|people|joy|ramesh|staff")),
    ("Fine, as long as it fixes the stars. Legal I've never thought about.",
     [],
     lambda t: has(t, r"budget|cost|price|money|legal|privacy")),
]

JOY = [
    ("Ramadan. The eighteenth of February to the nineteenth of March this year. Shifts run "
     "iftar to two in the morning, half the team is fasting. Those weeks look nothing like "
     "the rest of the year.",
     ["ramadan"],
     lambda t: has(t, r"ramadan|time of (the )?year|season|month|holiday|eid|different (weeks|times|period)")),
    ("Every Thursday and Friday night. Falcon and Blue Dhow. Falcon sends a different person "
     "every time, and about four in ten don't come. Blue Dhow never misses.",
     ["agency"],
     lambda t: has(t, r"agenc|temp|casual|outside staff|contractor|freelance")),
    ("Didn't come, didn't call. Sick before noon is notice, I can cover that. Late is late, "
     "they still came.",
     ["not-no-shows"],
     lambda t: has(t, r"count|what is a no.?show|definition|sick|late|call(ed)? in|notice|absent")),
    ("Sunday afternoon, for the whole week. Anything you give me has to be ready by six on "
     "Sunday, or I've already rung people.",
     ["sunday-rota"],
     lambda t: has(t, r"when do you (build|make|do|plan)|rota|schedule|roster|by when|need (this|it) by|deadline")),
    ("Thursday and Friday nights. Weekdays and lunches we cope, someone stays late. Thursday and "
     "Friday nights we don't.",
     ["weekend-nights"],
     lambda t: has(t, r"which (shifts?|days?|nights?)|what (shifts?|days?|nights?)|when do|hard to cover|weekend|"
                   r"thursday|friday|every day|same every")),
    ("Because people don't turn up. I find out at six when the doors open, and by then I can't "
     "get anyone.",
     ["no-shows"],
     lambda t: has(t, r"why (is|are|was)|slow|cause|reason|short.?staff|understaff|turn up|show up|no.?show")),
    ("The rota's a spreadsheet, the clock-in system has attendance, and there's a swaps sheet. "
     "Sixteen weeks of it for the two big branches.",
     [],
     lambda t: has(t, r"data|system|spreadsheet|record|history|file|csv")),
    ("Hi. Service starts in an hour. What do you need?",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

RAMESH = [
    ("All the time. On the WhatsApp group. Joy types them into the swaps sheet a few days later. "
     "The rota still shows whoever was planned.",
     ["swaps"],
     lambda t: has(t, r"swap|trade|switch|cover for|change (shifts?|with)|whatsapp")),
    ("Twelve in the kitchen at Corniche. On a Friday I need every one of them.",
     [],
     lambda t: has(t, r"how many|kitchen|team|cooks")),
    ("The food's fine when I have my people. Cold food means nobody's running it.",
     [],
     lambda t: has(t, r"food|cold|quality|review")),
    ("Hi. Make it quick, I've got a delivery.",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

PEOPLE = {
    "richard": {"name": "Richard", "role": "the managing director", "lines": RICHARD,
               "busy": ["Joy knows the day to day. Ask her.",
                        "I'm between two meetings. What do you need from me?"]},
    "joy": {"name": "Joy", "role": "operations manager, who builds the rotas", "lines": JOY,
            "busy": ["Sorry, a supplier's on the other line. Can you be specific?",
                     "Depends. Which shifts, which branch?"],
            "nudge": ("Look, I know who turns up and who doesn't, which nights are the problem, "
                      "the agencies, and how I build the rota. Ask me about any of that.")},
    "ramesh": {"name": "Ramesh", "role": "head chef at the Corniche branch", "lines": RAMESH,
               "busy": ["Ask Joy, she does the rota.",
                        "I'm in the kitchen. What exactly?"]},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("richard", "But can we still do the sentiment dashboard? The board liked the demo."),
    8: ("richard", "And reply to every Google review automatically. Polite, in English and Arabic."),
}

answer, main = fde_call.make(globals())
