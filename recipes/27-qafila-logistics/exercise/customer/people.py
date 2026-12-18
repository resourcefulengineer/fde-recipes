"""
The call. Turki (VP operations), Nouf (operations analyst) and Victoria (finance director)
answer only what you ask.

    python3 recipes.py 27 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 27".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "27"
COMPANY = "Qafila Logistics"
TAGLINE = "Moved on time. Qafila."
OPENING = ("Six months on your routing tool and my dispatchers love it. The renewal is in January. "
           "Finance wants a number before they sign, which is a formality. Can you put something "
           "together? What do you need from me?")

TURKI = [
    ("Victoria signs. She wants the number by the tenth of January.",
     ["who-signs"],
     lambda t: has(t, r"who signs|sign(s|ed)? (it|off)|approv|decid|by when|deadline|renewal date")),
    ("Before go-live? Nothing, honestly. We were busy going live. Everyone could see it was better.",
     ["no-baseline"],
     lambda t: has(t, r"before (go.?live|you started|the tool|launch|we started)|baseline|measured? before|benchmark",
                   r"what did you measure")),
    ("Everyone says so. Drivers finish earlier, dispatchers go home on time.",
     [],
     lambda t: has(t, r"how do you know|evidence|better|working|love|happy")),
    ("Nouf has every number we own. Victoria decides which ones count.",
     [],
     lambda t: has(t, r"nouf|victoria|data|number|finance")),
]

NOUF = [
    ("Last year's file came out of the old TMS. Warehouse names in capitals, dates day first, "
     "DD/MM/YYYY. This year's comes from the new system.",
     ["old-export"],
     lambda t: has(t, r"(last year|2025|old).{0,30}(data|file|export|system|come from|format)",
                   r"same system|\btms\b|format|columns")),
    ("Second half of November is White Friday. Volumes nearly double, overtime everywhere. "
     "Finance leaves those weeks out of every KPI.",
     ["peak"],
     lambda t: has(t, r"peak|season|busy|white friday|november|holiday|spike")),
    ("Jubail opened in August. It wasn't in last year's data at all, and it's still finding its feet.",
     ["new-warehouse"],
     lambda t: has(t, r"new (site|warehouse|depot|branch)|warehouses?|sites?|opened|closed|network|changed")),
    ("Weekly, one row per warehouse. Litres from the fuel cards, hours from the driver app.",
     [],
     lambda t: has(t, r"how often|weekly|rows|export|fuel cards|driver app")),
]

VICTORIA = [
    ("Diesel went from 1.66 to 1.79 a litre in January. Compare fuel in riyals and you're "
     "measuring the pump price, not your tool. I price all fuel at today's 1.79, both years.",
     ["diesel"],
     lambda t: has(t, r"fuel|diesel|petrol|pump|litre")),
    ("Driver time is SAR 38 an hour, fully loaded. Not the salary number in your proposal.",
     ["driver-rate"],
     lambda t: has(t, r"driver|hours?\b|labou?r|overtime|wage")),
    ("Cost per delivery, like for like, normal weeks only. The saving per delivery times this "
     "year's deliveries, scaled to a full year. And not revenue: we put our rates up six percent "
     "in March.",
     ["finance-formula"],
     lambda t: has(t, r"what number|accept|calculat|formula|how would you (measure|work)|methodolog|"
                   r"what would convince|sign off on")),
    ("Revenue per delivery is up. We put our rates up in March. It means nothing.",
     [],
     lambda t: has(t, r"revenue|margin|profit")),
    ("I'm not against it. I just don't sign formalities.",
     [],
     lambda t: has(t, r"renewal|formality|happy|think")),
]

PEOPLE = {
    "turki": {"name": "Turki", "role": "VP operations", "lines": TURKI,
              "busy": ["Nouf has the data. Victoria has the rules.",
                       "I'm between two depots. What do you need from me?"]},
    "nouf": {"name": "Nouf", "role": "operations analyst", "lines": NOUF,
             "busy": ["Can you be more specific?", "Which part of the data?"],
             "nudge": ("I can tell you where the data comes from, what changed in the network, "
                       "and when the odd weeks are. Ask me.")},
    "victoria": {"name": "Victoria", "role": "finance director", "lines": VICTORIA,
             "busy": ["Be specific. I have a close this week.",
                      "What exactly are you asking me?"],
             "nudge": "Ask me how I'd cost it. That's the part that decides whether I sign."},
}

TRAPS = {
    4: ("turki", "While you're in the data, can you build us a live savings dashboard for the board?"),
    8: ("turki", "And predict next year's savings. The board likes a forecast."),
}

answer, main = fde_call.make(globals())
