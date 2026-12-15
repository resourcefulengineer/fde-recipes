"""
The call. Stuart (operations director), Divya (returns supervisor at the airport) and
Hamad (head of customer care) answer only what you ask.

    python3 recipes.py 02 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 02".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "02"
COMPANY = "Rimal Rent-a-Car"
TAGLINE = "Keys in five minutes."
OPENING = ("We have nine branches and about three hundred returns a day. Cars come back with "
           "damage and my staff miss it. I want AI checking the return photos. The vendor "
           "already gives us a damage score for every photo. How fast can you switch it on?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
DIVYA = [
    ("Ha. The airport return bay is underground. After six only half the bay lights are on. "
     "Park in the wrong row and the light score drops under 0.5, and then the model sees a "
     "dent in every shadow, and misses the real ones. We send someone out with a torch.",
     ["bad-light"],
     lambda t: has(t, r"\blight|dark|night|evening|shadow|torch|lamp|bright|underground|lighting|"
                   r"hard to (read|see|tell)|blurr|bad photo|photo quality|quality of the photo")),
    ("Glass. It's weak on glass. A windscreen chip comes out at 0.3, 0.4. Rear window, side "
     "windows, same thing. And a chip counts at any size. It spreads into a crack in a week.",
     ["glass"],
     lambda t: has(t, r"\bmiss|glass|windscreen|windshield|window|chip|crack|false negative|"
                   r"(not|n't) (catch|see|spot|pick)|weak|blind spot|bad at")),
    ("Not always five. If the car's parked nose to the wall, they skip that side. Some days "
     "it's four photos. Busy evenings, three.",
     ["missing-photos"],
     lambda t: has(t, r"(all|every|five|5) (the )?(photos|pictures|angles|sides|panels)|missing|skip|"
                   r"how many (photos|pictures)|always (get|take)|incomplete")),
    ("Five photos per car: front, rear, both sides, windscreen. The counter app sends them to the "
     "vendor, a score comes back in a few seconds.",
     [],
     lambda t: has(t, r"how (do|does) (you|the|staff|it).*(photo|picture|take|work)|process|walk me|step by step|today")),
    ("We do about forty returns a night at the airport. One supervisor, me, two staff.",
     [],
     lambda t: has(t, r"how many|volume|per (day|night)|a (day|night)|staff|team")),
    ("Hi. I've got a queue of cars outside. What do you need?",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon|evening))\b") and len(t) < 25),
]

HAMAD = [
    ("Damage that was already there. Half of all disputes. It's on the checkout sheet from "
     "pickup, the customer shows us their own photo, and we look stupid.",
     ["pre-existing"],
     lambda t: has(t, r"disput|argu|push ?back|contest|object|challenge|complain|appeal|fight")
     and not has(t, r"cost|how much|time")),
    ("My team does. A person signs every charge. And the customer has to see the damage before "
     "they leave the counter. Once they're in a taxi it's a dispute, every time.",
     ["charge-before-leaving"],
     lambda t: has(t, r"who (decides|signs|approves|charges)|decide|sign off|approv|before (they|the customer) leave")),
    ("Anything smaller than a two dirham coin, about two centimetres, is wear and tear. It's in "
     "the contract. We can't charge for it.",
     ["coin-rule"],
     lambda t: has(t, r"charg(e|eable)|count as|counts as|what is damage|definition|contract|wear and tear|"
                   r"how (big|small)|size|minimum|scratch")),
    ("Two hours of my team, per dispute. We waive six in ten. Honestly, a wrong flag costs us "
     "more than a small scratch we missed.",
     ["dispute-cost"],
     lambda t: has(t, r"cost|how much|how long|time does|expensive|price of")),
    ("Hi. I've got thirty open disputes. Go ahead.",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon|evening))\b") and len(t) < 25),
]

STUART = [
    ("Last year we wrote off about three hundred and ten thousand dirhams. Damage we found "
     "after the next customer had the car. By then you can't prove who did it.",
     ["write-offs"],
     lambda t: has(t, r"why|goal|trying to|if (you|we) do nothing|nothing changes|pain|cost you|"
                   r"what (do|would) you (want|need)|lose|losing|write.?off")),
    ("Divya runs returns at the airport, she'll tell you how it really works. Hamad handles "
     "anything a customer argues about.",
     [],
     lambda t: has(t, r"who (else|should|knows|does)|team|people|divya|hamad")),
    ("The vendor says anything over 0.5 is damage. That's what we paid for.",
     [],
     lambda t: has(t, r"vendor|model|score|threshold|accura|how good|trust")),
    ("Before the summer peak. The board wants a number.",
     [],
     lambda t: has(t, r"deadline|when|date|launch|weeks|timeline")),
    ("Money is fine if it stops the write-offs. Legal is Hamad's problem.",
     [],
     lambda t: has(t, r"budget|price|legal|privacy|data")),
]

PEOPLE = {
    "stuart": {"name": "Stuart", "role": "the operations director", "lines": STUART,
              "busy": ["Ask Divya, she knows the returns floor.",
                       "I have the board at three. What do you need from me?"]},
    "divya": {"name": "Divya", "role": "returns supervisor at the airport branch", "lines": DIVYA,
              "busy": ["Sorry, a car just came in. What exactly do you need?",
                       "Depends. Can you ask that more specifically?"],
              "nudge": ("Look, I know how the photos are taken, when they're useless, what the "
                        "model misses, and what my staff skip. Ask me about any of that.")},
    "hamad": {"name": "Hamad", "role": "head of customer care", "lines": HAMAD,
              "busy": ["Can you be more specific? I've got a customer on hold.",
                       "That's not really mine. What do you need to know?"],
              "nudge": ("I deal with what customers dispute, what we can charge for, and who signs "
                        "off. Ask me about those.")},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("stuart", "While you're at it, can it estimate the repair cost from the photo? Then we just charge the card."),
    8: ("stuart", "And read the fuel gauge and the mileage off the dashboard photo. That's simple, no?"),
}

answer, main = fde_call.make(globals())
