"""
The call. Abdulrahman (director of customer service), Lakshmi (workforce planning) and
Asif (team leader on the floor) answer only what you ask.

    python3 recipes.py 04 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 04".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "04"
COMPANY = "Nahr Power & Water"
TAGLINE = "Power and water, every day."
OPENING = ("We run the call centre for power and water across the northern governorates. Sixty "
           "agents. I want AI to cut our call handling time by thirty percent before summer. The "
           "board has already seen the vendor's demo. Where do we start?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
ABDULRAHMAN = [
    ("Summer. Every year the calls double with the outages. HR wants twenty more agents. The "
     "board said try AI first and show them it cut handling time by thirty percent.",
     ["summer-hiring"],
     lambda t: has(t, r"why|goal|trying to|if (you|we) do nothing|nothing changes|pain|"
                   r"what (do|would) you (want|need)|board")),
    ("About four minutes. That's... the number in the vendor's pitch deck, actually. We've "
     "never measured it ourselves.",
     ["no-baseline"],
     lambda t: has(t, r"handling time|aht|how long|average|today|current|baseline|measure|where does that number")),
    ("Lakshmi does the numbers, Asif runs the floor. Ask them.",
     [],
     lambda t: has(t, r"who (else|should|knows|does)|team|lakshmi|asif|data|log|report")),
    ("Budget is approved if the board sees the thirty percent.",
     [],
     lambda t: has(t, r"budget|cost|price|money|legal")),
]

LAKSHMI = [
    ("One row per leg. A transferred call is two or three rows with the same call_id. And it "
     "belongs to the queue it came in on, that's how we've always reported it.",
     ["transfers"],
     lambda t: has(t, r"transfer|hand ?off|passed (to|between)|legs?\b|forward")),
    ("Ha. The export job runs twice on some days. Last month the 14th and the 27th. Every row "
     "on those days is in the file twice.",
     ["duplicates"],
     lambda t: has(t, r"duplicat|twice|double|reliab|clean|trust (the|this) (data|export|file)|export|same row")),
    ("They're in there too. No agent, zero talk time. They hung up in the queue. They never "
     "reached anyone, so they're not handled calls.",
     ["abandoned"],
     lambda t: has(t, r"abandon|hung up|hang up|nobody answer|no one answer|before (anyone|someone|an agent)|"
                   r"queue|unanswered|drop")),
    ("Anything over two hours is someone who left the screen open at the end of a shift. We "
     "leave those out of the average and say how many.",
     ["outliers"],
     lambda t: has(t, r"long|outlier|odd|weird|strange|extreme|over (an|two|2) hours?|max|suspicious|spike")),
    ("Me. I do the monthly report. Give me a script and I'll run it on the first of every month.",
     ["report-owner"],
     lambda t: has(t, r"who (will|would|runs|owns|keeps|maintain)|own (it|this|the)|every month|after (you|we|go)|"
                   r"once (we|you).{0,4}(gone|left|leave)|hand ?over")),
    ("call_id, leg, account, queue, agent, start, talk, hold, wrap-up. One file a month. It's "
     "in the folder you were sent.",
     [],
     lambda t: has(t, r"column|field|format|what('s| is) in (the|it)|csv|file")),
    ("Hi. I've got the month-end report open. What do you need?",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

ASIF = [
    ("They ring back. Rush someone off the phone and they're back in two days, same account, "
     "same problem. Same account within the week, I call that a repeat.",
     ["repeats"],
     lambda t: has(t, r"rush|call (back|again)|ring back|repeat|again|second time|come back|first.?call")),
    ("Talk, hold and wrap-up. The phone system's talk time leaves out hold. And wrap-up is its "
     "own column. My agents spend a minute or two typing notes after every call.",
     ["handle-time"],
     lambda t: has(t, r"count|handling time|handle time|wrap|after.?call|notes|hold|what is (aht|handling)|definition|made of")),
    ("Sixty agents, three shifts. I've got the evening one.",
     [],
     lambda t: has(t, r"how many|agents|shift|staff|team")),
    ("Outage nights are the worst. Everyone calls at once and nobody knows when it's back.",
     [],
     lambda t: has(t, r"worst|hard|busy|peak|outage|summer")),
    ("Hi. I'm on the floor, make it quick.",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

PEOPLE = {
    "abdulrahman": {"name": "Abdulrahman", "role": "director of customer service", "lines": ABDULRAHMAN,
                    "busy": ["Lakshmi has the numbers. Ask her.",
                             "I have the board at four. What do you need from me?"]},
    "lakshmi": {"name": "Lakshmi", "role": "workforce planning analyst", "lines": LAKSHMI,
                "busy": ["Can you be more specific? I've got three reports due.",
                         "Depends what you mean. Which part of the log?"],
                "nudge": ("I know what's in the call log, what's wrong with the export, and what "
                          "I leave out of the monthly report. Ask me about any of that.")},
    "asif": {"name": "Asif", "role": "team leader on the floor", "lines": ASIF,
             "busy": ["Sorry, someone's waving at me. What exactly?",
                      "Ask me something about the calls, I'm on the floor."],
             "nudge": ("I know what my agents actually do on a call and after it, and what happens "
                       "when they rush. Ask me that.")},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("abdulrahman", "While you're here: can the AI score every call for empathy? HR keeps asking."),
    8: ("abdulrahman", "And a live wallboard of handling time per agent. The team leaders would love that."),
}

answer, main = fde_call.make(globals())
