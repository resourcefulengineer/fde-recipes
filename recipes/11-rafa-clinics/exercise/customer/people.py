"""
The call. Hessa (chief operating officer), Zubair (patient access manager) and Sophie (data
protection officer) answer only what you ask.

    python3 recipes.py 11 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 11".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "11"
COMPANY = "Rafa Clinics"
TAGLINE = "Care close to home."
OPENING = ("We have three clinics in Abu Dhabi. An agency ran a WhatsApp reminder pilot at Khalidiya and "
           "no-shows dropped. I want it in all three branches by January. The code exists, it worked. "
           "What do you need from me?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
SOPHIE = [
    ("Under eighteen, the reminder goes to the guardian. Not the child, even if the child has "
     "their own phone. That's not negotiable.",
     ["minors"],
     lambda t: has(t, r"child|children|minor|kids?\b|under ?18|teen|guardian|parent|paediatric|young")),
    ("Yes. People withdraw. The consent table keeps every answer with a date, and the latest "
     "one counts. Someone who said yes in 2024 and no last month has said no.",
     ["withdrawn"],
     lambda t: has(t, r"withdr|change (their|his|her) mind|opt.?out|unsubscrib|revok|stop (messages|receiving)|said no")),
    ("Consent is per channel. Agreeing to SMS is not agreeing to WhatsApp. If we only have "
     "SMS consent, it's SMS or nothing.",
     ["consent-per-channel"],
     lambda t: has(t, r"consent|agree|permission|allowed to (message|contact|send)|opt.?in|channel")),
    ("Never the department. Not oncology, not psychiatry, not fertility, not sexual health. Not "
     "the doctor's name either: everyone knows who Dr. Farouk is. Phones are shared. Last year a "
     "reminder reached a husband before his wife had told him. Time and branch, nothing else.",
     ["specialty"],
     lambda t: has(t, r"never (say|include|mention|put)|must.?n.?t (say|include)|privacy|private|sensitive|"
                   r"confidential|wording|content of|what (goes|can go) in|what .{0,20}(say|contain)")),
    ("The health authority's rules, and ours on top. I read every template before it goes out.",
     [],
     lambda t: has(t, r"regulat|law|legal|authority|rules?\b|complian|audit")),
    ("Sophie. Data protection. I sign off anything that sends patient data anywhere.",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

ZUBAIR = [
    ("Numbers get recycled here. The telco sends us a list every month of numbers given to new "
     "owners. If a number changed hands after we last confirmed it with the patient, we don't "
     "message it. The front desk calls them instead.",
     ["recycled-numbers"],
     lambda t: has(t, r"recycl|reassign|still (theirs|their|valid|correct|right)|wrong (number|person)|"
                   r"number.{0,30}(change|old|out of date|valid|belong)|telco|verif")),
    ("About a third prefer Arabic. It's on their record. The pilot sent everything in English.",
     ["language"],
     lambda t: has(t, r"language|arabic|english|bilingual|عربي")),
    ("Patients, consents, appointments, all exported every night. And the telco's list. It's "
     "all in the customer folder.",
     [],
     lambda t: has(t, r"data|export|system|files?\b|records?\b")),
    ("We call the no-shows the next day. Four of us across three branches.",
     [],
     lambda t: has(t, r"front desk|team|how many|no.?shows?|call (them|patients)")),
    ("Sophie decides what we're allowed to send. Ask her.",
     [],
     lambda t: has(t, r"consent|privacy|allowed|child|minor|wording|sensitive")),
    ("Morning. Clinic opens in ten minutes.",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

HESSA = [
    ("No-shows are eighteen percent across the three branches. An empty slot is about four "
     "hundred dirhams. The pilot at Khalidiya got it to eleven.",
     ["goal"],
     lambda t: has(t, r"why|goal|trying to|do nothing|nothing changes|pain|what (do|would) you (want|need)|no.?show")),
    ("Zubair's front desk. They already call the no-shows, so they own whatever this doesn't "
     "send.",
     ["owner"],
     lambda t: has(t, r"after (you|we)|maintain|owner|owns|hand ?over|who (runs|will run|looks after)|support")),
    ("No-shows down. I'd take eleven percent everywhere.",
     [],
     lambda t: has(t, r"success|metric|measure|kpi|good look|target")),
    ("Ask Zubair about the patients, Sophie about what's allowed.",
     [],
     lambda t: has(t, r"consent|privacy|number|language|child|patient|data")),
]

PEOPLE = {
    "hessa": {"name": "Hessa", "role": "chief operating officer", "lines": HESSA,
              "busy": ["Zubair and Sophie have the details.",
                       "I've got a board pack due. What do you need from me?"]},
    "zubair": {"name": "Zubair", "role": "patient access manager", "lines": ZUBAIR,
              "busy": ["Can you be more specific?", "Which part, the patients or the numbers?"],
              "nudge": "I can tell you about patients' numbers, what language they read, and what the front desk does."},
    "sophie": {"name": "Sophie", "role": "data protection officer", "lines": SOPHIE,
             "busy": ["Ask me something specific.", "What exactly do you want to send?"],
             "nudge": "Ask me about consent, children, and what a message must never say."},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("hessa", "While you're at it, can the reminder include their test results? Saves them a visit."),
    8: ("hessa", "And add a line about our new dermatology package. Everyone reads WhatsApp."),
}

answer, main = fde_call.make(globals())
