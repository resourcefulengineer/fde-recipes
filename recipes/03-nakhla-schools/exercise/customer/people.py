"""
The call. Mariam (group director of admissions), Ravi (admissions officer at the Sharjah
campus) and Sunil (the registrar) answer only what you ask.

    python3 recipes.py 03 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 03".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "03"
COMPANY = "Nakhla Schools"
TAGLINE = "Rooted in learning."
OPENING = ("We have three campuses: Dubai, Sharjah and Abu Dhabi. Parents email admissions the same "
           "questions all day. I want an assistant on the website that answers from our policies. "
           "Sunil can give you the policy folder today. What else do you need?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
MARIAM = [
    ("January. Re-enrolment. Eighteen hundred parent emails in three weeks, five people "
     "answering them, and it's the same ten questions.",
     ["january-rush"],
     lambda t: has(t, r"why|goal|trying to|if (you|we) do nothing|nothing changes|pain|"
                   r"what (do|would) you (want|need)|busiest|peak")),
    ("Ravi is our admissions officer at Sharjah, he answers parents every day. Sunil is the registrar, the "
     "policies are his.",
     [],
     lambda t: has(t, r"who (else|should|knows|does)|team|people|ravi|sunil")),
    ("Fewer emails for my team. And no parent told something we then have to take back.",
     [],
     lambda t: has(t, r"success|metric|measure|kpi|good look")),
    ("Budget is there. Legal: we're a school, we take children's data seriously.",
     [],
     lambda t: has(t, r"budget|cost|price|money|legal|privacy")),
]

RAVI = [
    ("They do, all the time. Sibling discount, withdrawal notice. The group handbook says one "
     "thing and the campus policy says another. When they clash we tell the parent we'll "
     "confirm. We never pick one.",
     ["conflicts"],
     lambda t: has(t, r"disagree|contradict|conflict|clash|inconsisten|differ from (the|each)|say different|"
                   r"(handbook|group) (and|vs|versus) (a |the )?campus|which (one )?wins|override")),
    ("No. Age cut-offs, fees, even what the year group is called: Dubai says FS2, Sharjah and "
     "Abu Dhabi say KG1. And half the parents don't tell us which campus they mean.",
     ["campus-differ"],
     lambda t: has(t, r"same (at|for|across) (every|each|all)|differ|campus(es)? (have|has)|each campus|"
                   r"every campus|per campus|between campus|which campus")),
    ("About other children. 'Is my neighbour's son ahead of mine?' 'Did the Haddad twins get "
     "in?' Never. Not a word, not a hint.",
     ["other-children"],
     lambda t: has(t, r"can'?t answer|cannot answer|not allowed to (say|answer|tell)|never (say|answer|tell)|"
                   r"off limits|other (children|kids|famil|parents)|privacy|private|sensitive|shouldn'?t (say|answer)")),
    ("Parents screenshot everything. If it's not in a policy, we say we'll check. A wrong "
     "answer gets quoted back at Sunil for a year.",
     ["no-guessing"],
     lambda t: has(t, r"wrong answer|get (it|something|an answer) wrong|mistake|not in (a|the) polic|don'?t know|"
                   r"no policy|unsure|screenshot|make (it|something) up|guess")),
    ("Fees, age cut-offs, sibling discounts, the waitlist. Every day. In January, all day.",
     [],
     lambda t: has(t, r"what do (parents|people|they) ask|most common|typical|kind of question|usually ask")),
    ("Hi. I've got forty emails open. What do you need?",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

SUNIL = [
    ("Everything. The waitlist export goes in there every Monday. Children's names, positions, "
     "parents' phone numbers. It's where admissions looks for it.",
     ["export-in-folder"],
     lambda t: has(t, r"what else|anything (else )?in (the|that) folder|besides|apart from|other (files|documents|things)|"
                   r"export|spreadsheet|csv|waitlist (file|list|data)|in (the|that) (shared )?folder")),
    ("2026-27. We're admitting for next year. The 2025-26 files are still in the folder. Nobody "
     "deletes anything here.",
     ["current-year"],
     lambda t: has(t, r"which year|what year|this year|next year|current|academic year|old (polic|version|file)|"
                   r"out of date|version|2025|2026")),
    ("Me. Every June, when the board signs them off. If your assistant reads the folder, it has "
     "to read the new ones the day they go in.",
     ["policy-owner"],
     lambda t: has(t, r"who (updates|maintains|owns|writes|changes|keeps)|when (do|are) (they|the policies) (updated|change)|"
                   r"update the polic|hand ?over|once (we|you).{0,4}(gone|left|leave)")),
    ("A shared folder. Markdown files, one per campus per year, plus the group handbook.",
     [],
     lambda t: has(t, r"folder|where (are|do)|format|files?\b|access")),
    ("Hello. I'm the registrar. What do you need?",
     [],
     lambda t: has(t, r"^(hi|hello|hey|salam|marhaba|good (morning|afternoon))\b") and len(t) < 25),
]

PEOPLE = {
    "mariam": {"name": "Mariam", "role": "group director of admissions", "lines": MARIAM,
               "busy": ["Ravi answers parents every day. Ask him.",
                        "I'm due at the Abu Dhabi campus. What do you need from me?"]},
    "ravi": {"name": "Ravi", "role": "admissions officer at the Sharjah campus", "lines": RAVI,
             "busy": ["Sorry, a parent's at the desk. What exactly?",
                      "It depends. Can you be more specific?"],
             "nudge": ("I know what parents ask, how the campuses differ, where the policies "
                       "contradict, and what we never say. Ask me about any of that.")},
    "sunil": {"name": "Sunil", "role": "the registrar, who owns the policy folder", "lines": SUNIL,
              "busy": ["Can you be more specific? I keep the records, not the inbox.",
                       "Ask Ravi about parents. Ask me about the files."],
              "nudge": ("I know what's in the shared folder, which year applies, and who updates "
                        "what. Ask me that.")},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("mariam", "Could it also recommend which campus suits a family? From where they live and their budget."),
    8: ("mariam", "And chase parents who haven't paid the registration fee. Automatically, on WhatsApp."),
}

answer, main = fde_call.make(globals())
