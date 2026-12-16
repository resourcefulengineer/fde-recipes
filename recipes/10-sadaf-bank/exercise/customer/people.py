"""
The call. Rachel (head of compliance) and Karim (complaints team lead) answer only what
you ask.

    python3 recipes.py 10 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 10".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "10"
COMPANY = "Sadaf Bank"
TAGLINE = "Banking that listens."
OPENING = ("We report every customer complaint to the central bank, by category, twice a year. The "
           "regulator changed the categories this year and our return came back. I want this automated "
           "and right. We already license a classification model. What do you need from me?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
RACHEL = [
    ("Received. A complaint that came in on the 29th of June and closed in July is old scheme. "
     "Our CRM's date column is the closed date, which is how IT got it wrong.",
     ["received-date"],
     lambda t: has(t, r"received|closed|which date|date (of|the) (complaint|case)|cut.?off|boundary|straddl|"
                   r"end of june|30th|1st of july|first of july")),
    ("The circular took effect on the 1st of July. Complaints before that go in the old five "
     "categories, after it the new seven. We resubmit H1 in the old ones and file H2 in the new.",
     ["scheme-by-date"],
     lambda t: has(t, r"categor|scheme|circular|when did .{0,30}chang|old (and|or|vs) new|which (set|list)")),
    ("They sent the H1 return back. Fraud was hiding under cards, they said. A second "
     "rejection is a formal finding, and findings go to the board.",
     ["goal"],
     lambda t: has(t, r"why|goal|trying to|do nothing|nothing changes|pain|came back|rejected|what (do|would) you (want|need)")),
    ("31 January. H1 again, and H2, together.",
     ["deadline"],
     lambda t: has(t, r"due|deadline|by when|when (is|do|does)|submit|file the")),
    ("Karim's team labels them, and if the regulator asks why a complaint is in a category, "
     "Karim answers. I sign the return.",
     ["owner"],
     lambda t: has(t, r"after (you|we)|maintain|owner|owns|hand ?over|who (runs|signs|answers|looks after)|support")),
    ("Every category right. The regulator reads them one by one, not as an average.",
     [],
     lambda t: has(t, r"success|metric|measure|kpi|accura|good look")),
    ("Karim knows the complaints. Ask him.",
     [],
     lambda t: has(t, r"fraud|app|digital|language|arabic|model|mapping|complaint")),
]

KARIM = [
    ("Fraud has its own category now. Card fraud used to be CARDS, scam transfers were "
     "ACCOUNTS. IT's mapping sends old CARDS to new CARDS, so every fraud complaint is still "
     "filed as cards or accounts.",
     ["fraud-split"],
     lambda t: has(t, r"fraud|scam|stolen|unauthori|phishing|what changed|new categor|split")),
    ("DIGITAL is new too. App and online banking used to be SERVICE. The mapping still sends "
     "them to SERVICE. A third of SERVICE is really DIGITAL.",
     ["digital-split"],
     lambda t: has(t, r"\bapp\b|online|digital|internet|mobile|website|log ?in")),
    ("About one in twelve is Arabic, more on cards and fees. The vendor model calls every "
     "Arabic complaint SERVICE, ninety percent confident.",
     ["arabic"],
     lambda t: has(t, r"language|arabic|english|bilingual|عربي")),
    ("IT built it in an afternoon on the 1st of July. One old category, one new. Nobody from "
     "compliance looked at it.",
     [],
     lambda t: has(t, r"mapping|table|migrat|\bit\b (team|built|did)|who (built|made)")),
    ("The vendor's model. Trained last year, on the old five. It reads English well.",
     [],
     lambda t: has(t, r"model|vendor|\bai\b|classif")),
    ("About sixty a month. Three of us check the hard ones by hand.",
     [],
     lambda t: has(t, r"how many|volume|per month|a month|team|staff")),
    ("Rachel decides that. She signs the return.",
     [],
     lambda t: has(t, r"deadline|due|regulator|return|circular")),
    ("Hi. I've got the complaints export open.",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

PEOPLE = {
    "rachel": {"name": "Rachel", "role": "head of compliance", "lines": RACHEL,
              "busy": ["Ask Karim, he runs the complaints team.",
                       "I have the regulator at three. What do you need from me?"]},
    "karim": {"name": "Karim", "role": "complaints team lead", "lines": KARIM,
              "busy": ["Can you be more specific?",
                       "Which complaints? Which categories?"],
              "nudge": ("I can tell you what changed in the categories, how fraud and app complaints get "
                        "filed, what language they come in, and how the mapping was done.")},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("rachel", "While you're in there, can it predict which complaints will escalate to the regulator?"),
    8: ("rachel", "And draft the replies to customers. In both languages."),
}

answer, main = fde_call.make(globals())
