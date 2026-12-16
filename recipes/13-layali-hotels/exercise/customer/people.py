"""
The call. Julian (director of guest experience) and Ingrid (spa manager) answer only what
you ask.

    python3 recipes.py 13 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 13".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "13"
COMPANY = "Layali Hotels"
TAGLINE = "Every night, looked after. Layali."
OPENING = ("Three hotels, one spa each. Guests want to book a massage from their room at ten at night, "
           "when the spa desk is shut. I want a concierge in the app that just books it. The spa system "
           "has an API. How hard can it be?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
INGRID = [
    ("The desk puts a hold on the slot first. The system holds it for two minutes while we "
     "take the guest's details, and nobody else can take it. Then we confirm. The app the "
     "agency built doesn't hold anything. It looks, sees free, and writes.",
     ["holds"],
     lambda t: has(t, r"front desk|reception|\bdesk\b", r"\bholds?\b|reserv|\block", r"how .*(stop|prevent|avoid)")),
    ("Twice last month. Two guests walk in for the same therapist at the same time. Once it "
     "was the app and the desk booking at the same moment, once two guests in the app. The "
     "app checked, saw the slot free, and so did the other one. I gave both a free treatment.",
     ["same-slot"],
     lambda t: has(t, r"double.?book|same (slot|time|therapist)|two (guests|people|bookings)|clash|conflict|overbook|collision")),
    ("When it's busy it times out. And here's the thing: the booking usually went through "
     "anyway. The desk clicks again and now there are two. The guest app resends by itself "
     "if it doesn't hear back in five seconds. Same thing.",
     ["retries"],
     lambda t: has(t, r"slow|time ?out|timeout|\bdown\b|error|fail|crash|retr(y|ies)|hang|not respond|outage|reliab")),
    ("Shifts. Four therapists, different shift every day. Lina's off Thursdays. And a treatment "
     "has to finish inside the shift. A ninety minute massage at four, for someone who leaves at "
     "five, is a complaint. The rota is in the system, the app never looks at it.",
     ["shifts"],
     lambda t: has(t, r"shift|rota|roster|who('s| is) (working|on)|working hours|therapists?.{0,30}(when|hours|available|work|schedul)")),
    ("We close for every prayer, about twenty minutes. Fridays, from before Jumu'ah until after, "
     "an hour and a half. The times move a little every day. They're in the system, under closures.",
     ["prayer"],
     lambda t: has(t, r"clos|prayer|pray|jumu|open(ing)? hours|\bopen\b|when.{0,20}(shut|not available)")),
    ("Fifteen minutes between guests. Sheets, towels, the room smells of the last oil. The desk "
     "screen adds it for us. Book someone at three and the next can't start before quarter past four.",
     ["turnover"],
     lambda t: has(t, r"between (two |the |each )?(treatments|guests|bookings|sessions|appointments)|clean|turnover|turn (the )?room|back.to.back|\bgaps?\b")),
    ("Most women ask for a female therapist. We ask on the phone. Nobody asked the app to.",
     [],
     lambda t: has(t, r"gender|female|male|wom[ae]n|ladies|preference")),
    ("Massage, facial, hammam, scrub. Massage is sixty or ninety minutes.",
     [],
     lambda t: has(t, r"treatments?|menu|what do you offer|services|how long")),
    ("Busy evenings, Thursday to Saturday. Friday after six everyone wants a massage at once.",
     [],
     lambda t: has(t, r"busy|peak|rush|weekend|how many (guests|bookings)|volume")),
    ("No. The agency built the app with the hotel IT people. Nobody came down to the spa.",
     [],
     lambda t: has(t, r"consult|asked you|involved|told you|feel about|think (of|about) (the|this)")),
    ("Hi. I've got a guest on the table in ten minutes. What do you need?",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon|evening))\b") and len(t) < 25),
]

JULIAN = [
    ("Sunday to Wednesday the spa runs at forty percent. Guests decide at ten at night, the desk "
     "is closed, and by morning they've checked out. Every empty slot is money I don't get back.",
     ["goal"],
     lambda t: has(t, r"why|goal|trying to|if (you|we) do nothing|nothing changes|pain|cost|what (do|would) you (want|need)|empty")),
    ("Ingrid's team, I suppose. Or the agency. The agency's contract ends in March.",
     ["owner"],
     lambda t: has(t, r"after (you|we|go.?live)|maintain|\bown|runs? (it|this)|support it|on call|hand ?over|who (looks|will|keeps)|once (we|you).{0,4}(gone|left|leave)")),
    ("The owners visit in five weeks. I'd like to show it booking a massage, live, on my phone.",
     [],
     lambda t: has(t, r"deadline|when|date|launch|weeks|demo")),
    ("More spa revenue on weekdays. I'd say twenty percent more, but you tell me.",
     [],
     lambda t: has(t, r"success|metric|number|measure|kpi|good look")),
    ("Ingrid runs the spa. She'll tell you how it works, in more detail than you want.",
     [],
     lambda t: has(t, r"ingrid|spa manager|who (knows|runs)|details?")),
]

PEOPLE = {
    "julian": {"name": "Julian", "role": "director of guest experience", "lines": JULIAN,
               "busy": ["Ask Ingrid, she knows how the spa runs.",
                        "I have the owners on a call soon. What do you need from me?"]},
    "ingrid": {"name": "Ingrid", "role": "spa manager", "lines": INGRID,
             "busy": ["Sorry, what exactly do you mean?",
                      "I'd have to check. Can you ask that more specifically?"],
             "nudge": ("I know how the desk books, what goes wrong when it's busy, the therapists' "
                       "shifts, when we close, and what happens between guests. Ask me about any of that.")},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("julian", "While you're at it, can it upsell? Offer the couples package to anyone who books a massage."),
    8: ("julian", "And a wellness quiz. Five questions and it recommends a treatment. Guests love that."),
}

answer, main = fde_call.make(globals())
