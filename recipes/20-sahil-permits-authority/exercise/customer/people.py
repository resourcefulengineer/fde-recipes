"""
The call. Amal (director of digital services), Farhan (head of infrastructure and
security) and Wafa (head of the permits section) answer only what you ask.

    python3 recipes.py 20 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 20".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "20"
COMPANY = "Sahil Permits Authority"
TAGLINE = "One permit, one window."
OPENING = ("The minister's office saw your demo last week and loved it. My officers spend forty "
           "minutes on every application working out what's missing. I want this live for the "
           "permit season. Can you ship what you showed us?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
AMAL = [
    ("Farhan's operations team, through the Sahab service desk. Not us in digital, we don't run "
     "servers.",
     ["owner"],
     lambda t: has(t, r"\bown|after (you|we|go.?live)|maintain|runs? (it|this)|support it|hand ?over|"
                   r"once (we|you).{0,4}(gone|left|leave)|once it.s live")),
    ("The permit season opens on 1 March. Applications triple. The minister's office knows the "
     "date too.",
     ["season"],
     lambda t: has(t, r"when|date|deadline|season|why now|by when|timeline|go.?live|how (soon|long)")),
    ("Forty minutes an application, and March is three times a normal month. I "
     "don't want a queue outside the building again.",
     [],
     lambda t: has(t, r"why|goal|what happens if|pain|matter")),
    ("Farhan handles all of that. He's already read your demo's traffic, I'm told.",
     [],
     lambda t: has(t, r"cloud|host|server|security|sso|log.?in|sign.?in|data|model|infra|depend|technical")),
    ("Ask Wafa. Her officers are the ones who'd be stuck.",
     [],
     lambda t: has(t, r"roll ?back|fail|goes wrong|fallback|backup plan|officers")),
    ("We have budget for this year's season. Not for two seasons.",
     [],
     lambda t: has(t, r"budget|cost|money|price")),
]

FARHAN = [
    ("That's what my logs caught. Your own setup sheet will have the rest. You wrote it.",
     [],
     lambda t: has(t, r"anything else|what else|else did you|other (things|calls|connections|services)")),
    ("Our firewall logs from the demo: your own login page, a model API in the United States, "
     "uploaded files going to a bucket in Frankfurt, and every error sent to some monitoring "
     "service. Four things that can't happen here.",
     ["four-calls"],
     lambda t: has(t, r"what did (you|the demo|it).{0,20}(see|connect|call|talk|reach|send)|connect(ed|s)? to|"
                   r"calls? out|firewall|traffic|depend|what (did|does) (it|the demo) (use|call|need)|"
                   r"what did you notice|what (did|do) you see")),
    ("Applicant data stays in the country. That's names, national ID numbers, the documents they "
     "upload. Logs and backups count too. People forget logs.",
     ["residency"],
     lambda t: has(t, r"what data|which data|data (has|must|needs?) to|stay in (the )?country|residen|"
                   r"sovereign|national id|personal data|backups?")),
    ("No external model calls. We have a GPU tenancy on Sahab, and you can run models on the "
     "council's approved list. If yours isn't on it, adding one takes a quarter.",
     ["approved-models"],
     lambda t: has(t, r"model|\bai\b|\bllm|gpu|inference")),
    ("Production runs on Sahab GovCloud, the in-country government cloud. Nothing else. And "
     "production has no outbound internet. None.",
     ["govcloud"],
     lambda t: has(t, r"where.{0,30}(run|host|deploy|live)|which cloud|cloud|hosting|host it|"
                   r"infrastructure|internet|outbound")),
    ("Everyone signs in through Hawiya, the government SSO. SAML only. Roles come from Hawiya "
     "groups: permit-officer and permit-supervisor. No local accounts, no passwords of your own.",
     ["hawiya-saml"],
     lambda t: has(t, r"sign.?in|log.?in|\bsso\b|identity|authenticat|accounts?|passwords?|hawiya|roles?\b|users?\b")),
    ("A security assessment. Six weeks, and the clock starts when I have your architecture and "
     "this plan. Not before.",
     ["assessment"],
     lambda t: has(t, r"before .{0,30}production|security (review|assessment|check)|assessment|approv|"
                   r"accredit|certif|sign.?off|go.?live")),
    ("Thursday nights, ten to two. That's the window for every change to production. Including "
     "rolling back.",
     ["change-window"],
     lambda t: has(t, r"change window|when can (you|we|i).{0,30}(change|deploy|release|push|update)|"
                   r"deploy|release|maintenance|window|downtime")),
    ("Rollback is Wafa's call, not mine. I just need it to fit in the window.",
     [],
     lambda t: has(t, r"roll ?back|fallback|goes wrong|fail")),
    ("If Amal says my team runs it, we run it. Through the service desk, like everything else "
     "on Sahab.",
     [],
     lambda t: has(t, r"\bown|after (you|we|go.?live)|maintain|runs? (it|this)|support")),
    ("Ask Amal about dates. My six weeks don't move.",
     [],
     lambda t: has(t, r"deadline|march|season|date|when")),
]

WAFA = [
    ("We go back to the paper checklist on the current portal. It's slow but it works. If it "
     "misbehaves, I decide, and we need to be back on paper within the same shift. Not the next day.",
     ["fallback"],
     lambda t: has(t, r"roll ?back|fallback|goes? wrong|fails?\b|breaks?|\bdown\b|plan b|backup plan|"
                   r"stops? working|misbehav|what do (your )?officers do")),
    ("Six officers. About twelve hundred applications in March. The checklist takes forty "
     "minutes each.",
     ["volume"],
     lambda t: has(t, r"how many|volume|applications|per (day|month)|how long")),
    ("Officers open each application, go through the paper checklist, and email the applicant "
     "what's missing. Every one by hand.",
     [],
     lambda t: has(t, r"today|currently|how do (you|they)|walk me|step by step|process")),
    ("Farhan would know. I just need it to work on a Sunday morning.",
     [],
     lambda t: has(t, r"cloud|sso|sign.?in|model|security|data|server")),
    ("That it tells an applicant something's missing when it isn't. They come to the counter "
     "angry, and it's my officers they shout at.",
     [],
     lambda t: has(t, r"worr|concern|afraid|matters")),
]

PEOPLE = {
    "amal": {"name": "Amal", "role": "director of digital services", "lines": AMAL,
               "busy": ["Farhan and Wafa know the details. Ask them.",
                        "The minister's office calls me every week about this. What do you need?"]},
    "farhan": {"name": "Farhan", "role": "head of infrastructure and security", "lines": FARHAN,
              "busy": ["Be specific. What do you need to know?", "That's not a question I can answer."],
              "nudge": ("I can tell you what your demo connected to, where production runs, what data stays "
                        "here, how staff sign in, where models run, what happens before production and "
                        "when changes happen. Pick one.")},
    "wafa": {"name": "Wafa", "role": "head of the permits section", "lines": WAFA,
              "busy": ["Sorry, I've got applicants waiting. What exactly?", "Can you ask that more simply?"],
              "nudge": "I know how my officers work today, how many applications we get, and what we do when a system breaks."},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("amal", "While you're moving it, can it also answer applicants on our public website? A chatbot."),
    8: ("amal", "And could it check title deeds against the land registry automatically? That would impress them."),
}

answer, main = fde_call.make(globals())
