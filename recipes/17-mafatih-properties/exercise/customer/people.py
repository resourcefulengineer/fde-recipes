"""
The call. Vikram (managing director) and Natasha (head of the lead desk) answer only what you ask.

    python3 recipes.py 17 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 17".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "17"
COMPANY = "Mafatih Properties"
TAGLINE = "Find the door. Mafatih."
OPENING = ("Four desks: Arabic, English, Russian, Hindi. Six hundred leads a week from WhatsApp, the "
           "website and the portals. The CRM routes them by language and it's wrong all the time. I "
           "want it fixed. AI, whatever it takes. Where do you start?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
NATASHA = [
    ("The Russian desk is Olga. One person. Last month a third of her leads came through the "
     "English queue first. The Hindi desk is worse. Every desk needs nine in ten of its own "
     "leads, or it's not worth having desks.",
     ["per-desk"],
     lambda t: has(t, r"each desk|which desk|per desk|every desk|desks? (suffer|worst|lose)|olga|wrong desk|"
                   r"how (bad|often)|misrout")),
    ("Pakistani clients write Urdu in Arabic letters. The CRM sees Arabic and sends it to the "
     "Arabic desk, who can't read it. Rohit on the Hindi desk reads Urdu. It should go to him.",
     ["urdu"],
     lambda t: has(t, r"urdu|pakistan")),
    ("Half the Russians write Russian in English letters. 'privet, ishu kvartiru'. On their "
     "phones they don't have the keyboard, or they're lazy. The CRM calls it English.",
     ["translit-ru"],
     lambda t: has(t, r"russian|cyrillic|translit")),
    ("Hinglish. 'bhai 2bhk chahiye JVC mein'. Most of my Indian clients write like that. The "
     "CRM sends it to English, and the English desk replies in a way that loses them.",
     ["hinglish"],
     lambda t: has(t, r"hinglish|indian|hindi")),
    ("Arabizi. Arabic in English letters, with numbers for the letters English doesn't have: "
     "3 for ain, 7 for ha. 'salam, 3ndi so2al'. The young ones all write like that. The CRM "
     "says English.",
     ["arabizi"],
     lambda t: has(t, r"arabizi|arab(ic|s)?.{0,25}(write|type|message|text)|(english|latin) letters|numbers (in|for|as)")),
    ("If they say which language they want, that wins. 'Hi, I want a villa. mumkin nitkallam "
     "3arabi?' goes to Arabic. Otherwise, whatever most of the message is in.",
     ["asks-language"],
     lambda t: has(t, r"\bmix|both languages|two languages|switch|which language (wins|do you|should)|ask(s|ed)? for|prefer|more than one language")),
    ("Names don't count, and nor do places. An English email signed 'شكرا، محمد' is English. "
     "The CRM sees two Arabic words and sends it to my Arabic desk.",
     ["names"],
     lambda t: has(t, r"\bnames?\b|signature|signs? off|signed|places|areas|locations|neighbourhood")),
    ("Five minutes. After that they've messaged three other agencies.",
     [],
     lambda t: has(t, r"how (fast|quick)|response time|minutes")),
    ("About six hundred a week. Arabic and Hindi desks get the most.",
     [],
     lambda t: has(t, r"how many|volume|per week|a week|a day")),
    ("No. Vikram bought the CRM at a conference.",
     [],
     lambda t: has(t, r"consult|asked you|involved|told you|feel about|think (of|about) (the|this)")),
    ("Hi. I've got leads waiting. What do you need?",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|privet|namaste|good (morning|afternoon))\b") and len(t) < 25),
]

VIKRAM = [
    ("A lead answered in five minutes converts three times better than one answered in an hour. "
     "A lead on the wrong desk takes an hour. We're paying the portals for leads we lose.",
     ["goal"],
     lambda t: has(t, r"why|goal|trying to|if (you|we) do nothing|nothing changes|pain|cost|what (do|would) you (want|need)")),
    ("Natasha's team, I suppose. Or the CRM vendor. They're in Bangalore.",
     ["owner"],
     lambda t: has(t, r"after (you|we|go.?live)|maintain|\bown|runs? (it|this)|support it|on call|hand ?over|who (looks|will|keeps)|once (we|you).{0,4}(gone|left|leave)")),
    ("The portals renew in February. I want the number before then.",
     [],
     lambda t: has(t, r"deadline|when|date|launch|weeks|february")),
    ("Leads answered in five minutes, in their language. You tell me the number.",
     [],
     lambda t: has(t, r"success|metric|measure|kpi|good look")),
    ("Natasha runs the lead desk. Ask her.",
     [],
     lambda t: has(t, r"natasha|lead desk|who (knows|runs)|details?")),
]

PEOPLE = {
    "vikram": {"name": "Vikram", "role": "managing director", "lines": VIKRAM,
               "busy": ["Ask Natasha, she sees every lead.",
                        "I'm showing a penthouse in twenty minutes. What do you need from me?"]},
    "natasha": {"name": "Natasha", "role": "head of the lead desk", "lines": NATASHA,
             "busy": ["Sorry, what exactly do you mean?",
                      "Depends who's writing. Ask me something specific."],
             "nudge": ("I know how Arabic, Indian, Pakistani and Russian clients actually write, what happens with "
                       "mixed messages and signatures, and which desk suffers most. Ask me about any of that.")},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("vikram", "While you're at it, can it score the leads? Who's rich, who's serious."),
    8: ("vikram", "And reply automatically, in their language, with three listings. Instant."),
}

answer, main = fde_call.make(globals())
