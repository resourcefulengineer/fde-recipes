"""
The call. Simon (commercial director) and Priya (demand planner) answer only what you ask.

    python3 recipes.py 09 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 09".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "09"
COMPANY = "Hilal Markets"
TAGLINE = "Your neighbourhood, stocked."
OPENING = ("We run three supermarkets in Bahrain. Ramadan is our biggest month and every year we get it "
           "wrong: too much of one thing, none of another. I want a proper forecast this time, with AI or "
           "whatever it takes. Priya has all the sales data. What do you need from me?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
PRIYA = [
    ("We ran out of cordial in Manama and Riffa from about day five last Ramadan. "
     "Dates too, in Riffa. So the sales file shows what we sold, not what "
     "people wanted. Closing stock zero means the shelf was empty that day.",
     ["stockouts"],
     lambda t: has(t, r"run out|ran out|stock.?outs?|empty shel|out of stock|availab|closing stock|lost sales|"
                   r"what (customers|people|shoppers) wanted|true demand|real demand|shelves?\b")),
    ("Families stock up. Dates and cordial go up by half or more the week before. The "
     "spreadsheet misses it every year.",
     ["pre-ramadan"],
     lambda t: has(t, r"before ramadan|week before|stock.?up|run.?up|lead.?up|prepar|days before")),
    ("That's the problem. The spreadsheet copies the same week last year, and Ramadan comes "
     "about eleven days earlier every year. The dates are in ramadan.csv. Moon sighting can "
     "move it a day.",
     ["ramadan-shift"],
     lambda t: has(t, r"moves?|moving|shift|earlier|calendar|lunar|hijri|which dates|same (date|week|day)s?|"
                   r"lines? up|align|when (is|does) ramadan|start date|how .{0,20}(method|spreadsheet|forecast) work")),
    ("Manama and Riffa since 2024. Muharraq opened in October 2025, so it has never had a "
     "Ramadan. The spreadsheet gives it zeros.",
     ["new-store"],
     lambda t: has(t, r"new store|muharraq|which stores|how many stores|all (the )?stores|opened|history")),
    ("No. Dates, cordial and pastry, a lot. Laban a little. Detergent and water don't care. Put a Ramadan lift on "
     "detergent and we'll be drowning in it.",
     ["not-everything"],
     lambda t: has(t, r"does everything|everything (sell|go|lift)|every product|all (the )?products|which (products|items)|what sells|categor|detergent|water|"
                   r"products? (go up|change|lift)")),
    ("Two files. sales.csv from the tills, stock.csv from the warehouse system, closing stock "
     "per store per product per day. Since January 2024.",
     [],
     lambda t: has(t, r"data|files?\b|csv|export|format|what (do you|have you) (have|got)")),
    ("Six products matter for this. Six weeks' lead time on dates. I order the rest weekly.",
     [],
     lambda t: has(t, r"products?\b|skus?\b|how many|lead time")),
    ("Ask Simon about money. I just do the numbers.",
     [],
     lambda t: has(t, r"budget|cost|money|price|promot|margin")),
    ("Hi. I've got the files open. Ask away.",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

SIMON = [
    ("Last Ramadan people came in for the basics and found empty shelves. They didn't just buy "
     "those at the hypermarket, they did their whole shop there. The year before, we binned two tonnes of "
     "pastry.",
     ["goal"],
     lambda t: has(t, r"why|goal|trying to|do nothing|nothing changes|pain|what (do|would) you (want|need)|cost of")),
    ("The dates come from Saudi with six weeks' lead time. That order goes in by the 28th of "
     "December. After that it's what we have.",
     ["order-deadline"],
     lambda t: has(t, r"when|deadline|by when|need (it|this) by|order (go|goes)|supplier|lead time|how long")),
    ("Priya. On her laptop. She's the only one who understands the spreadsheet.",
     ["owner"],
     lambda t: has(t, r"after (you|we)|maintain|owner|owns|hand ?over|who (runs|will run|looks after|updates)|support")),
    ("Fewer empty shelves, less in the bin. You tell me the number.",
     [],
     lambda t: has(t, r"success|metric|measure|kpi|good look")),
    ("Priya has the data. Ask her.",
     [],
     lambda t: has(t, r"data|sales|stock|store|product|ramadan|forecast")),
]

PEOPLE = {
    "simon": {"name": "Simon", "role": "the commercial director", "lines": SIMON,
             "busy": ["Ask Priya, she has the numbers.",
                      "I'm between two suppliers. What do you need from me?"]},
    "priya": {"name": "Priya", "role": "demand planner", "lines": PRIYA,
              "busy": ["Which part? The data, the stores, the products?",
                       "Can you be more specific?"],
              "nudge": ("I can tell you how the spreadsheet works, what happened last Ramadan, which "
                        "stores and products have history, and what changes before Ramadan starts.")},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("simon", "While you're at it, can it set our promotion prices? The hypermarket undercuts us on cordial."),
    8: ("simon", "And a dashboard for the store managers. Live sales against the forecast."),
}

answer, main = fde_call.make(globals())
