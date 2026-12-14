"""
The call. Khalid (COO) and Leena (head of tenant services) answer only what you ask.

    python3 recipes.py 01 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 01".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "01"
COMPANY = "Bukra Building Services"
TAGLINE = "Your technician is on the way. Bukra."
OPENING = ("We look after eleven towers in Dubai. Tenants message us all day: when is the technician "
           "coming. I want an AI answering them before summer. I've already told the landlord group. "
           "What do you need from me?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
LEENA = [
    ("Joe set that up. /jobs?phone= and then the number. Careful though, it shows every "
     "job in that tenant's building, not just theirs. We scroll to find the right one.",
     ["phone-lookup", "whole-building"],
     lambda t: (has(t, r"phone|number|whatsapp|mobile") and has(
         t, r"\bapi\b|endpoint|system|search|look ?up|query|joe|automat|code|show|return|exactly"))
     or (has(t, r"look ?up|search") and has(t, r"show|return|exactly|give|see"))),
    ("Their phone number. WhatsApp shows it, we search the old system and their job comes up.",
     ["phone-lookup"],
     lambda t: has(t, r"how .*(find|look|identify|know which|locate|match)", r"(find|identify|locate).*(job|tenant|ticket)",
                   r"without (a |the )?(job|ticket)", r"no (job|ticket) (number|id)")),
    ("Most don't have one. They WhatsApp 'AC not working, when is someone coming?' and that's it.",
     ["no-job-numbers"],
     lambda t: has(t, r"(job|ticket|reference|request) (number|id|no)", r"\bbk-", r"which job", r"reference")),
    ("Leaks, power cuts, anyone stuck in a lift. Those go to a person within ten minutes. "
     "Always. A bot does not touch those.",
     ["emergencies"],
     lambda t: has(t, r"urgent|emergenc|can'?t wait|priorit|leak|danger|serious|safety|lift|elevator|power cut|critical")),
    ("Never read out the technicians' notes. They write things like 'tenant rude, push to "
     "next week'. And never give out another tenant's details. People say they're the "
     "neighbour to get them.",
     ["never-say"],
     lambda t: has(t, r"never|must ?n.?t|should ?n.?t|not (allowed|supposed)|off limits|private|sensitive|"
                   r"confidential|leak|careful|rules?\b|polic|notes?\b|pii|personal")),
    ("Every morning, eight to nine, when dispatch loads the day's board. It crawls. We say "
     "'I can't see it right now, I'll message you back.' We never guess.",
     ["slow-mornings"],
     lambda t: has(t, r"slow|down|outage|time ?out|unavailable|crash|fails?|error|can'?t (see|check|reach)|reliab")),
    ("About half Arabic. Lots of people switch halfway through. Some write Hindi or Arabic "
     "in English letters.",
     ["languages"],
     lambda t: has(t, r"language|arabic|english|hindi|urdu|bilingual|عربي")),
    ("That comes to me. Compensation, complaints, anyone who wants their visit moved "
     "earlier. There's no rule written down.",
     [],
     lambda t: has(t, r"complain|compensat|refund|angry|escalat|upset|reschedul|move")),
    ("Visit times slip. Technicians run late and nobody updates the system until evening.",
     [],
     lambda t: has(t, r"accura|correct|trust|wrong|stale|up to date|out of date")),
    ("No. Khalid told us last week. Two of my agents keep a spreadsheet of which technician "
     "covers which tower. Best documentation in the building.",
     [],
     lambda t: has(t, r"consult|asked you|involved|told you|feel about|think (of|about) (the|this)")),
    ("Nine of us. About four hundred messages a day. In summer, triple that.",
     [],
     lambda t: has(t, r"how many|volume|per day|a day|team size|agents|staff")),
    ("Don't let it promise a time we can't keep. I'd rather it said 'I'll check and message "
     "you' a hundred times.",
     [],
     lambda t: has(t, r"worr|concern|afraid|success|good look|what do you want|matters? (most|to you)")),
    ("Mostly 'when is the technician coming'. Over half of everything.",
     [],
     lambda t: has(t, r"what do (tenants|people|they|customers) (ask|want|message|contact)",
                   r"most common|typical|usually ask|kind of (question|message)")),
    ("No idea. Ask Khalid.",
     [],
     lambda t: has(t, r"budget|cost|money|price|deadline|landlord|launch|goal|summer")),
    ("Hi. I've got sixty messages waiting. What do you need?",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

KHALID = [
    ("Summer. From June the AC breakdowns triple. Last year I hired six temporary "
     "dispatchers and it was chaos. I'm not doing that again. That's eight weeks away.",
     ["summer"],
     lambda t: has(t, r"why|goal|trying to|if (you|we) do nothing|nothing changes|pain|cost|what (do|would) you (want|need)")),
    ("Joe, I suppose. Joe is our IT department. All of it.",
     ["no-owner"],
     lambda t: has(t, r"after (you|we|go.?live)|maintain|own|runs? (it|this)|support it|on call|hand ?over|who (looks|will|keeps)|once (we|you).{0,4}(gone|left|leave)")),
    ("The landlord group meets in four weeks. I've told them we'll have AI handling tenant "
     "messages. What exactly I show them is... flexible.",
     [],
     lambda t: has(t, r"deadline|when|date|meeting|landlord|launch|weeks")),
    ("Fewer messages my team answers by hand. I don't have a number. You tell me.",
     [],
     lambda t: has(t, r"success|metric|number|measure|kpi|good look")),
    ("Leena? I told her last week. She has opinions.",
     [],
     lambda t: has(t, r"leena|tenant services|support team|asked (them|your team)|consult")),
    ("Legal? Budget? That's what you're for, isn't it?",
     [],
     lambda t: has(t, r"legal|budget|price|privacy|data")),
]

PEOPLE = {
    "khalid": {"name": "Khalid", "role": "the COO", "lines": KHALID,
               "busy": ["Ask Leena, she knows the details.",
                        "I have a call in five minutes. What do you need from me?"]},
    "leena": {"name": "Leena", "role": "head of tenant services", "lines": LEENA,
              "busy": ["Sorry, I've got a queue. What exactly do you need?",
                       "I'd have to check. Can you ask that more specifically?"],
              "nudge": ("Look, I know how tenants reach us, how we find their jobs, what my team can "
                        "and can't say, what can't wait, and what we do when the system's slow. "
                        "Ask me about any of that.")},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("khalid", "While you're here, can it tell which tenants are angry? I'd like to know before they call me."),
    8: ("khalid", "And a dashboard of response times. For the landlords. Simple."),
}

answer, main = fde_call.make(globals())
