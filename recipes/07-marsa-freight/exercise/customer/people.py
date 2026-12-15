"""
The call. Ghanim (managing director) and Huda (customs clearance supervisor) answer only
what you ask.

    python3 recipes.py 07 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 07".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "07"
COMPANY = "Marsa Freight"
TAGLINE = "From the quay to your door."
OPENING = ("We clear about three hundred import shipments a week through Dammam and Jeddah. Every one "
           "has a customs declaration, and my clerks type every one into our system by hand. I want AI "
           "reading them. A contractor already built something and it read every demo scan perfectly. "
           "What do you need from me?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
HUDA = [
    ("Then it's been amended. Someone fixed one date and not the other. Half the time the "
     "Hijri one is right, half the time the other. We never guess: a person checks it.",
     ["date-conflict"],
     lambda t: has(t, r"(both|two) dates", r"disagree|don.?t (match|agree)|mismatch|conflict|amend|differ")),
    ("Back to front. The OCR reads Arabic lines right to left, so you get 1447/05/17, year "
     "first. And on our documents it's always day before month. Never the American way.",
     ["rtl-dates"],
     lambda t: has(t, r"back ?to ?front|order|format|day.{0,12}month|month.{0,12}day|year first",
                   r"(read|ocr|scan|come out|look like).{0,25}dates?", r"dates?.{0,25}(read|ocr|scan|come out|look like)")),
    ("Depends who filed it. Lots are dated Hijri, some with the Gregorian date on a second "
     "line, some Gregorian only. Our system only takes Gregorian, so the clerks convert with "
     "the month table in the ERP. It's hijri_months.json, I'll send it.",
     ["hijri"],
     lambda t: has(t, r"hijri|calendar|gregorian|islamic|\bdates?\b|when (it was|they were) (issued|filed)")),
    ("Depends who filled it in. Lots use Arabic digits, ٤٥٠٠ not 4500. And their thousands "
     "mark and decimal point are different characters, not a comma and a dot.",
     ["arabic-digits"],
     lambda t: has(t, r"digit|numeral|amounts?\b|figures|number format",
                   r"how (are|is) (the )?(numbers?|values?).{0,20}(written|shown|printed|look)")),
    ("Usually written out. ريال سعودي, دولار أمريكي, درهم. Sometimes just ر.س. Hardly ever "
     "SAR or USD, unless an English agent filed it.",
     ["currency-words"],
     lambda t: has(t, r"currenc|riyal|dollar|\bsar\b|\busd\b|dirham|\baed\b")),
    ("Saudi customs prints them in Arabic. About half have English labels too. The other "
     "half are Arabic only. Not one English word on them.",
     ["arabic-only"],
     lambda t: has(t, r"language|arabic|english|bilingual|labels?\b|عربي")),
    ("Phone photos. Drivers snap them at the port. The OCR puts a confidence number at the "
     "top. Under 0.8 we re-key the whole thing. Same if there's a question mark where it "
     "couldn't read a character, or a line is missing.",
     ["low-confidence"],
     lambda t: has(t, r"trust|bad scan|blur|photo|quality|confiden|unreadable|re-?key|can'?t read|illegible|"
                   r"smudg|accura|which scans|scan quality|ocr", r"when (does|do|should) (a person|someone|you) (check|look|re)")),
    ("Anything over a million riyals, I look at myself. Any currency, so a dollar invoice "
     "counts at three seventy-five. That's not changing.",
     ["high-value"],
     lambda t: has(t, r"always|yourself|sign ?off|high.?value|large|expensive|threshold|limit|million|approv|big ones?")),
    ("Our clearance system takes Gregorian dates, Western digits, the HS code as digits. It "
     "checks nothing. Whatever goes in, goes to customs.",
     [],
     lambda t: has(t, r"system|erp|where does it go|format.*(need|want|take)|what (fields|data)")),
    ("Three clerks. About three hundred a week. Double that in Q1.",
     [],
     lambda t: has(t, r"how many|volume|per week|a week|team size|clerks|staff")),
    ("Ask Ghanim. He gets the fines.",
     [],
     lambda t: has(t, r"cost|fine|penalt|budget|money|deadline|goal")),
    ("Hi. I've got forty declarations on my desk. Go ahead.",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

GHANIM = [
    ("A wrong value or HS code is a customs fine, and the container sits at the port while "
     "it's fixed. Demurrage is six hundred riyals a day. Keying one by hand takes six minutes. "
     "I'd rather it was slow than wrong.",
     ["cost-of-error"],
     lambda t: has(t, r"cost|fine|penalt|wrong|mistake|error|go(es)? bad|price of")),
    ("Q1 is peak. Last year the backlog hit two days and I hired two temporary clerks. They "
     "keyed half of it wrong. I'm not doing that again.",
     ["goal"],
     lambda t: has(t, r"why|goal|trying to|do nothing|nothing changes|pain|what (do|would) you (want|need)")),
    ("Huda. Her team re-keys today, so they'd work whatever the machine isn't sure of. She "
     "decides the rules, not me.",
     ["review-owner"],
     lambda t: has(t, r"review|queue|who (owns|checks?|works?|decides?|runs?|maintains?|looks?)|owner|after (you|we) (go|leave)|hand ?over|maintain")),
    ("Fewer hours keying. Nothing wrong going to customs. You tell me the number.",
     [],
     lambda t: has(t, r"success|metric|measure|kpi|good look")),
    ("Ask Huda. She's seen every kind of scan there is.",
     [],
     lambda t: has(t, r"date|digit|arabic|language|currenc|scan|ocr|field|format")),
]

PEOPLE = {
    "ghanim": {"name": "Ghanim", "role": "the managing director", "lines": GHANIM,
               "busy": ["Huda knows the details. Ask her.",
                        "I've got a shipping line on hold. What do you need from me?"]},
    "huda": {"name": "Huda", "role": "customs clearance supervisor", "lines": HUDA,
             "busy": ["Can you be more specific? I've got a pile here.",
                      "Which part? The scans, the dates, the numbers?"],
             "nudge": ("I can tell you what the scans look like, what language, how dates and numbers "
                       "are written, which ones we don't trust, and what I always check myself.")},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("ghanim", "While you're in there, can it check the HS code is right for the goods? Customs "
                  "fines us for wrong codes."),
    8: ("ghanim", "And WhatsApp the customer when their declaration clears. They all ask."),
}

answer, main = fde_call.make(globals())
