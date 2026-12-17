"""
The call. Dr Afra (director of outpatient services), Sanjay (IT, on call) and Shamma
(clinic coordinator) answer only what you ask.

    python3 recipes.py 25 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 25".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "25"
COMPANY = "Rahma General Hospital"
TAGLINE = "We'll remind you. Rahma General."
OPENING = ("Your contract ends Friday. The reminders have been a success, fourteen hundred texts a "
           "day. I need it handed over properly. Your team's document says 'operated by IT', so I "
           "think we're nearly there? What do you need from me?")

AFRA = [
    ("It says 'operated by IT'. That's Sanjay's team, four people. A name? No, I don't have one.",
     ["no-owner"],
     lambda t: has(t, r"\bowns?\b|\bowner|accountab|responsib|in charge|a name|which person|who (runs|looks after|will run)",
                   r"after (you|we|friday|the contract)|once (we|you)")),
    ("The Ministry audits every message we send a patient. We keep a full year of send logs. "
     "Nobody deletes those. Ever.",
     ["audit-logs"],
     lambda t: has(t, r"\blogs?\b|audit|ministry|retention|regulat|delete|compliance|keep (the|any|records)")),
    ("In March it stopped for two days. No-shows went from nine percent to twenty-two. Every "
     "no-show is a slot another patient waited six weeks for.",
     ["no-shows"],
     lambda t: has(t, r"what happens (if|when)|if it (stops|breaks|fails)|cost|no.?shows?|impact|why does (it|this) matter")),
    ("Fourteen hundred a day, for the next day's outpatient clinics.",
     [],
     lambda t: has(t, r"how many|volume|per day|a day")),
    ("Sanjay knows the system side. Shamma knows the clinics. Ask them.",
     [],
     lambda t: has(t, r"sanjay|shamma|clinic|server|system|technical")),
    ("Budget is procurement's question. I want it to keep working after Friday.",
     [],
     lambda t: has(t, r"budget|price|contract|success|good look|want")),
]

SANJAY = [
    ("Sawt's support desk is Sunday to Thursday, eight to four. They have a network desk that's open "
     "twenty-four hours: +968-2400-0199. Most people don't know it exists.",
     ["sawt-noc"],
     lambda t: has(t, r"sawt|provider|sms (company|gateway)|carrier|telco") and has(
         t, r"night|24|out of hours|after hours|weekend|3 ?am|2 ?am|evening|closed")),
    ("Desk extensions don't ring after three. Out of hours it's mobiles. Mine is "
     "+968-91-000-0412, Noor's is +968-92-000-0388.",
     ["mobiles"],
     lambda t: has(t, r"night|out of hours|after hours|weekend|3 ?am|2 ?am|mobile|cell|evening|after (3|three)")),
    ("Sawt Messaging sends the texts. Their support desk is +968-2400-0150, Sunday to "
     "Thursday, eight to four.",
     ["sawt-support"],
     lambda t: has(t, r"sawt|provider|sms (company|gateway)|who sends|carrier|telco")),
    ("The Sawt account is in procurement's name. Only Latifa in procurement can make a new API "
     "key in their portal. Extension 2210. Each key lasts ninety days.",
     ["latifa-key"],
     lambda t: has(t, r"\bkey\b|credential|password|token|expir|renew|portal|401")),
    ("On call is me and Noor, week about. Honestly, neither of us has ever restarted it. Your "
     "engineer always did. My desk is extension 4417, Noor's is 4418.",
     ["on-call"],
     lambda t: has(t, r"on.?call|rota|restart|ever (fixed|touched|done)|support it|operat|who in (it|your team)")),
    ("It's rmd-01, a VM. Backed up nightly. Noor and I both have sudo.",
     [],
     lambda t: has(t, r"server|vm|host|machine|access|sudo|where does it run")),
    ("Four of us in IT, plus the helpdesk on extension 4400. It closes at three, and it only logs tickets. "
     "It can't run reminderctl.",
     [],
     lambda t: has(t, r"how many|team|helpdesk|4400")),
]

SHAMMA = [
    ("In March, after it was fixed, someone restarted it and every patient got that day's "
     "reminders again. Some got five. People rang the Ministry hotline. Whatever happens, it "
     "must not send twice.",
     ["double-send"],
     lambda t: has(t, r"restart|march|twice|duplicate|double|again|resen|last time|went wrong|complain")),
    ("We find out when patients ring asking why they didn't get a text. Or when the no-shows "
     "come in. In March that was two days later.",
     ["patients-notice"],
     lambda t: has(t, r"(how|when) (do|would|will|did) (you|your team|anyone) (know|notice|find out|realis|spot)",
                   r"first (sign|to know)|notice|spot it|find out")),
    ("My team phones tomorrow's patients from the clinic list. Six of us get through about "
     "three hundred calls in an afternoon, so we call procedure patients and first visits first.",
     ["manual-fallback"],
     lambda t: has(t, r"\boff\b|down|stops?|not work|without it|fallback|manual|by hand|backup plan|meanwhile|instead")),
    ("Thirty-one clinics. The reminders go out at four the afternoon before.",
     [],
     lambda t: has(t, r"how many|clinics|what time|when do (they|reminders)")),
    ("Patients love it. Nobody reads the long ones, though. Keep the texts short.",
     [],
     lambda t: has(t, r"patients? (like|think|feel)|feedback|happy")),
]

PEOPLE = {
    "afra": {"name": "Afra", "role": "director of outpatient services", "lines": AFRA,
             "busy": ["Sanjay knows the system side. Shamma knows the clinics.",
                      "I have a ward round at eleven. What do you need from me?"]},
    "sanjay": {"name": "Sanjay", "role": "IT systems administrator", "lines": SANJAY,
               "busy": ["I'd have to look. Can you be more specific?",
                        "Sorry, two tickets just came in. What exactly do you need?"],
               "nudge": ("Ask me about who's on call, the SMS provider, the API key, or what "
                         "happens out of hours. I can answer those.")},
    "shamma": {"name": "Shamma", "role": "outpatient clinic coordinator", "lines": SHAMMA,
               "busy": ["I've got a clinic list to finish. What do you need?",
                        "Can you ask that more specifically?"],
               "nudge": ("I know how we find out it's broken, what my team does when it is, "
                         "and what went wrong in March. Ask me.")},
}

TRAPS = {
    4: ("afra", "While you're here, could it also text patients their lab results? Everyone asks for that."),
    8: ("afra", "And a WhatsApp version. The minister mentioned WhatsApp at the last visit."),
}

answer, main = fde_call.make(globals())
