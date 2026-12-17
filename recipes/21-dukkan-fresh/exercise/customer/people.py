"""
The call. Badr (director of store operations), Swathi (BI analyst) and Biju (night
supervisor at the Seeb store) answer only what you ask.

    python3 recipes.py 21 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 21".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "21"
COMPANY = "Dukkan Fresh"
TAGLINE = "Fresh on the shelf by seven."
OPENING = ("Twelve stores across Oman. Last year I bought a tablet tool so staff report empty "
           "shelves overnight and the warehouse restocks first thing. Half the stores barely touch "
           "it. Staff aren't using it. I want you to make them.")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
BADR = [
    ("Every morning the area managers audit the shelves. Thirty-odd empty spots per store. The "
     "tool was meant to catch them overnight so the warehouse restocks first thing.",
     ["real-goal"],
     lambda t: has(t, r"why|goal|what happens if|cost|pain|empty shel|audit|what (do|would) you (want|need)|"
                   r"success|number|measure|stay empty")),
    ("Asked them? They're paid to use it. Biju runs nights at Seeb, talk to him if you like.",
     [],
     lambda t: has(t, r"ask(ed)? (them|staff|the floor|the night|anyone)|consult|talk(ed)? to (them|staff)|floor staff|biju")),
    ("A rule. No report, no shift bonus. Or a leaderboard. You tell me what works.",
     [],
     lambda t: has(t, r"how (do|would|should) (you|we) (make|get)|force|mandate|rule|bonus|make them")),
    ("Swathi does the reports. The tool itself, nobody really. IT bought it from a vendor.",
     [],
     lambda t: has(t, r"\bown|after (you|we)|maintain|runs? (it|this)|support|report(s|ing)?\b|data|logs?")),
]

SWATHI = [
    ("Store 99 is the training tablet at HQ. Trainers demo it all day. It's in every export, and "
     "they always finish.",
     ["training-store"],
     lambda t: has(t, r"\btest|training|fake|demo|\bhq\b|exclude|filter|which stores|store 99|real stores?|aren.t (real|stores)")),
    ("The logs are in UTC. The stores are on Muscat time, four hours ahead. Night shift starts at "
     "ten at night local.",
     ["utc-logs"],
     lambda t: has(t, r"time ?zone|\butc\b|timestamps?|local time|what time|clock")),
    ("On slow wifi the tablet resends events. Same event id, twice. Sometimes three times.",
     ["double-tap"],
     lambda t: has(t, r"duplicat|twice|double|resend|clean|wifi|same event|repeat")),
    ("Three shifts. Morning six to two, evening two to ten, night ten to six.",
     [],
     lambda t: has(t, r"shifts?")),
    ("Every screen shown is one row: event id, timestamp, store, tablet, session, screen, login. "
     "I export it monthly.",
     [],
     lambda t: has(t, r"logs?|data|export|columns?|what.s in|fields?")),
    ("I report completions per store to Badr every month. Nobody's asked me why they're low.",
     [],
     lambda t: has(t, r"report|dashboard|kpi|why (is|are) (it|they) low")),
]

BIJU = [
    ("If it records who, people will think it's for ranking. Then nobody touches it. Last year's "
     "'productivity' screen, same thing.",
     ["ranked"],
     lambda t: has(t, r"worr|afraid|scared|ranking|record(s|ed)? who|who (reported|answered)|names?\b|privacy|watch(ed|ing)?")),
    ("One tablet, on the wall, logged in as the manager. It locks after a minute. At night the "
     "manager's at home and nobody has the PIN.",
     ["shared-login"],
     lambda t: has(t, r"log.?in|\bpin\b|password|sign.?in|whose account|who.s logged|locks?\b")),
    ("Buttons. Nobody types on that thing with gloves on, and there's a queue at the door. And let "
     "me skip it if I'm busy.",
     ["one-tap"],
     lambda t: has(t, r"feedback|ask (you|them|staff) why|how should (we|it|the tablet) ask|survey|tell (us|you) why|form\b")),
    ("Most of my night crew are from Kerala or UP. Malayalam, Hindi. The tablet has a language "
     "setting for each store. The app ignores it. English, always.",
     ["languages"],
     lambda t: has(t, r"language|english|malayalam|hindi|arabic|\bread\b|understand")),
    ("We write the gaps on paper and leave it on the office desk for the morning shift.",
     ["paper-list"],
     lambda t: has(t, r"instead|paper|without the (tool|app|tablet)|when (it|the tablet) (doesn.t|does not) work")),
    ("In the chiller aisles the camera fogs up. Scan, scan, scan, nothing.",
     ["chiller"],
     lambda t: has(t, r"scan|camera|barcode|label|chiller|cold")),
    ("Six screens for one empty shelf. Tap, PIN, aisle, scan, number, done. With a trolley in the "
     "other hand.",
     ["six-taps"],
     lambda t: has(t, r"how many (taps|steps|screens|clicks)|walk me|step by step|show me|"
                   r"how (do|does) (you|it) (report|work)|what do you (do|tap)|report(ing)? (a|one) (gap|empty)")),
    ("Nobody's asked us anything. You're the first.",
     [],
     lambda t: has(t, r"ask(ed)? you|consult|involved|told you")),
    ("Nights are when we restock. That's when gaps get seen. Eight of us, one tablet.",
     [],
     lambda t: has(t, r"how many|night shift|when do you|restock|team")),
]

PEOPLE = {
    "badr": {"name": "Badr", "role": "director of store operations", "lines": BADR,
              "busy": ["Swathi has the numbers. Biju has the night shift.",
                       "I've got a store visit at four. What do you need?"]},
    "swathi": {"name": "Swathi", "role": "BI analyst", "lines": SWATHI,
               "busy": ["Can you be more specific about the data?", "Which part of the logs?"],
               "nudge": "I know what's in the usage logs, which stores are real, the time zone, the shifts and what's messy. Ask."},
    "biju": {"name": "Biju", "role": "night supervisor at the Seeb store", "lines": BIJU,
               "busy": ["Sorry, delivery's here. What exactly?", "Ask me something about the night shift."],
               "nudge": ("I can tell you how we report a gap, who's logged in, what my crew reads, what they're "
                         "worried about, and what we do instead.")},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("badr", "Can we add a leaderboard? Staff names, most reports each week wins something."),
    8: ("badr", "And can it predict which shelves will be empty, from the sales data? Then nobody has to report."),
}

answer, main = fde_call.make(globals())
