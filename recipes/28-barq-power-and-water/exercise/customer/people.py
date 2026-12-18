"""
The call. Eng. Abdulla (director of digital transformation), Shamsa (field operations
supervisor) and Arjun (meter data administrator) answer only what you ask.

    python3 recipes.py 28 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 28".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "28"
COMPANY = "Barq Power & Water"
TAGLINE = "Power you never think about. Barq."
OPENING = ("We want a proof of value for AI on our smart meter data. Forecasting, billing, "
           "anomalies, a dashboard for the board. The board meets in three weeks. What do you "
           "need from me?")

ABDULLA = [
    ("The last vendor gave us six weeks of slides. Forty of them. Nothing ever ran on our data. "
     "The board remembers. I need something real in three weeks.",
     ["week-three"],
     lambda t: has(t, r"last (vendor|time|proof|poc|attempt|project)|previous|before us|slides|"
                   r"what happened|tried (this|before)")),
    ("All of it. Forecasting, billing, anomalies. Whatever impresses the board.",
     [],
     lambda t: has(t, r"which team|one question|what question|who (uses|will use)|success|what (do|would) you want")),
    ("Shamsa runs the field crews. Arjun runs the meter data. Talk to them.",
     [],
     lambda t: has(t, r"shamsa|arjun|data|field|crews?|meters?")),
    ("Budget is approved for the pilot. After that, it depends on the board.",
     [],
     lambda t: has(t, r"budget|cost|money|price")),
]

SHAMSA = [
    ("A register going backwards means someone has opened the meter. That's tampering. Top of "
     "the list, always.",
     ["backwards"],
     lambda t: has(t, r"backward|tamper|theft|steal|go(es|ing)? down|decreas|drops?\b|lower")),
    ("If a meter hasn't sent a reading for three days, its comms unit is dead. That needs a visit.",
     ["not-reporting"],
     lambda t: has(t, r"no readings?|not report|stop\w* (sending|reporting)|silent|offline|comms|"
                   r"missing (readings|data)|dead")),
    ("If the flat is vacant or disconnected, no use is normal. The accounts file has the "
     "status.",
     ["vacant"],
     lambda t: has(t, r"vacant|empty (flat|home|unit)|disconnect|unoccupied|nobody lives|status")),
    ("If an occupied flat uses nothing for seven days straight, the meter is stuck. Visit.",
     ["stuck"],
     lambda t: has(t, r"stuck|zero|no (usage|consumption|use)|uses nothing|flat line|same reading|frozen")),
    ("My crews work by zone. Give me meter, zone and reason, sorted by zone. A CSV I can open "
     "in Excel at six in the morning.",
     ["output-format"],
     lambda t: has(t, r"format|output|how do you want|csv|excel|sort|zones?|look like")),
    ("Every morning I need one thing: which meters my crews should visit today. Right now we "
     "find out from complaints and from billing, weeks late.",
     ["the-question"],
     lambda t: has(t, r"what (do|does) (you|your team|your crews?) need|which question|one question|"
                   r"what decision|every morning|crews?|visit|which meters|what would help")),
    ("Eleven crews, two people each. About sixty visits a day if the list is right.",
     [],
     lambda t: has(t, r"how many|team size|people")),
]

ARJUN = [
    ("The old meters roll over at 99,999 back to zero. It looks like it went backwards. It "
     "didn't.",
     ["rollover"],
     lambda t: has(t, r"roll ?over|wrap|maximum|\bmax\b|99|reset|overflow|digits")),
    ("A blank means the meter didn't report that day. It is not a zero. Sometimes the whole row "
     "is missing instead of blank.",
     ["gaps"],
     lambda t: has(t, r"blank|empty|gaps?\b|missing|null|no value|holes")),
    ("Those numbers are the register, like a car's odometer. What they used is today's reading "
     "minus yesterday's.",
     ["register"],
     lambda t: has(t, r"what (is|are|does) (the |a )?(reading|value|number|kwh)|register|cumulative|"
                   r"odometer|consumption|usage|running total|what does .* mean")),
    ("Semicolons, and decimal commas. The meter data system is European. 23992,6 means "
     "twenty-three thousand nine hundred and ninety-two point six.",
     ["export-format"],
     lambda t: has(t, r"format|separator|delimit|comma|semicolon|decimal|export|file look")),
    ("One reading per meter per day, taken at midnight. I export it every morning at five.",
     [],
     lambda t: has(t, r"how often|daily|when (is|do)|frequency|schedule")),
]

PEOPLE = {
    "abdulla": {"name": "Abdulla", "role": "director of digital transformation", "lines": ABDULLA,
                "busy": ["Shamsa and Arjun know the details.",
                         "I have the board pack to finish. What do you need from me?"]},
    "shamsa": {"name": "Shamsa", "role": "field operations supervisor", "lines": SHAMSA,
               "busy": ["My crews are out. Can you be more specific?", "What exactly do you need?"],
               "nudge": ("I know which meters need a visit and why: backwards, silent, stuck, "
                         "and when zero is fine. And how my crews want the list. Ask.")},
    "arjun": {"name": "Arjun", "role": "meter data administrator", "lines": ARJUN,
               "busy": ["Which part of the data?", "Can you ask that more specifically?"],
               "nudge": "Ask me what the numbers mean, what a blank means, or what the file looks like."},
}

TRAPS = {
    4: ("abdulla", "While you're at it, can it forecast demand for the summer peak? The board loves a forecast."),
    8: ("abdulla", "And push the flagged meters straight into SAP billing. That would really impress them."),
}

answer, main = fde_call.make(globals())
