"""
The call. Graham (VP operations) and Deepa (senior duty manager) answer only what you ask.

    python3 recipes.py 16 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 16".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "16"
COMPANY = "Falak Ground Services"
TAGLINE = "On the stand, on time. Falak."
OPENING = ("We handle ninety turns a day at Muscat. Three shifts. At every shift change the duty manager "
           "writes a handover, and they're bad. We already have a summariser the ops team uses. I want "
           "it writing the handovers. What do you need from me?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
DEEPA = [
    ("A duty manager signs it off, by name, in the log. 'Signed off by Deepa.' Cleaned up, "
     "cleared, mopped: none of that closes a safety item. Until there's a name, it's open.",
     ["sign-off"],
     lambda t: has(t, r"sign(ed)?.?off|who (can|may|is allowed to) close|close (a |the )?safety|signature|signs? it")),
    ("All the time. A GPU fixed at six fails again at nine. Then it should come back, with "
     "when it first went wrong. Not as something new.",
     ["reopens"],
     lambda t: has(t, r"\bagain\b|re-?open|recur|break(s)? twice|fail(s)? twice")),
    ("Nobody writes the ticket number when it's fixed. They write 'BL4 back in service' or "
     "'tug 6 brakes replaced'. The kit list with what people call things is equipment.json.",
     ["kit-names"],
     lambda t: has(t, r"fixed|closed|resolved|sorted|how .{0,20}(close|mark|clear)|ticket numbers?|"
                   r"back in service|what (do )?(people|they) (write|call)|kit|equipment")),
    ("Fuel, FOD, injuries, near misses, smoke, fire. Whatever the log says. Half of them get "
     "tagged OPS because the ramp lead is in a hurry, and 'minor FOD' is still FOD.",
     ["safety-words"],
     lambda t: has(t, r"safety|danger|hazard|\bfod\b|fuel|injur|what counts|\btags?\b|categor")),
    ("The handover says 'this shift' about everything. A belt jam from three shifts ago reads "
     "like it happened an hour ago. I need to know when it was first raised.",
     ["when"],
     lambda t: has(t, r"first (reported|raised|logged)|how old|\bage\b|when .{0,30}(raised|reported|happened|started|logged)|"
                   r"three shifts|carried (forward|over)|this shift|timestamp")),
    ("Notes are one shift. Coffee machine, canteen hours. If nobody writes it again next shift, "
     "it's gone. Today they live forever and bury the things that matter.",
     ["notes-expire"],
     lambda t: has(t, r"\bnotes?\b|routine|small stuff|coffee|non.?safety|housekeeping|"
                   r"how long .{0,20}(stay|last|keep)|expire|forget")),
    ("At the 0545 briefing, on the screen in the crew room. Ten lines fit. I have two minutes "
     "before the first push.",
     ["one-screen"],
     lambda t: has(t, r"how long|read (it|the handover)|briefing|length|\bscreen\b|lines|0545|format")),
    ("Ninety turns a day, three duty managers a day, five rotating. Nobody writes them the same way.",
     [],
     lambda t: has(t, r"how many|volume|turns|rota|who writes")),
    ("No. Graham saw the summariser in a demo.",
     [],
     lambda t: has(t, r"consult|asked you|involved|told you|feel about|think (of|about) (the|this)")),
    ("Hi. I've got a pushback crew short. What do you need?",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

GRAHAM = [
    ("An audit finding. Two handovers in a row missed a fuel spill on stand 7. It was still "
     "there at the next shift. The regulator wants to know what we've changed by April.",
     ["goal"],
     lambda t: has(t, r"why|goal|trying to|if (you|we) do nothing|nothing changes|pain|cost|what (do|would) you (want|need)|audit")),
    ("The duty managers. All five of them, I suppose. They rotate.",
     ["owner"],
     lambda t: has(t, r"after (you|we|go.?live)|maintain|\bown|runs? (it|this)|support it|on call|hand ?over (of|to)|who (looks|will|keeps)|once (we|you).{0,4}(gone|left|leave)")),
    ("The regulator's follow-up is in April.",
     [],
     lambda t: has(t, r"deadline|when|date|launch|weeks|april")),
    ("No missed safety items. That's the only number the regulator asks about.",
     [],
     lambda t: has(t, r"success|metric|measure|kpi|good look")),
    ("Deepa is our most senior duty manager. She'll tell you how it really works.",
     [],
     lambda t: has(t, r"deepa|duty manager|who (knows|writes)|details?")),
]

PEOPLE = {
    "graham": {"name": "Graham", "role": "VP operations", "lines": GRAHAM,
               "busy": ["Ask Deepa, she does the handovers.",
                        "I've got an airline on the phone in five. What do you need from me?"]},
    "deepa": {"name": "Deepa", "role": "senior duty manager", "lines": DEEPA,
              "busy": ["Sorry, what exactly do you mean?",
                       "Depends. Ask me something specific."],
              "nudge": ("I know how people close things in the log, what counts as safety, who can close it, "
                        "what the handover gets wrong about time, and how I read it. Ask me about any of that.")},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("graham", "While you're at it, can it predict which equipment breaks next? We have years of logs."),
    8: ("graham", "And send the handover to every ramp agent on WhatsApp. Automatically."),
}

answer, main = fde_call.make(globals())
