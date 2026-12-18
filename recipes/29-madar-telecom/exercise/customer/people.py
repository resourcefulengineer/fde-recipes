"""
The call. Fahad (head of revenue assurance), Muna (revenue assurance analyst) and Laura
(information security) answer only what you ask.

    python3 recipes.py 29 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 29".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "29"
COMPANY = "Madar Telecom"
TAGLINE = "Always in range. Madar."
OPENING = ("Ibrahim wrote our SIM reconciliation script and left in 2023. It finds real money, and "
           "your team has been keeping it alive. When your engagement ends, can you keep "
           "maintaining it for us? A support contract, whatever it takes. What do you need from me?")

FAHAD = [
    ("Muna runs it every month. She'd own it if she could. She's an analyst, not a developer, "
     "and she's scared of it.",
     ["owner"],
     lambda t: has(t, r"\bowns?\b|\bowner|who (would|will|could|runs|maintains|looks after)|instead of us|"
                   r"if we (didn't|don't|left|leave)|in.?house")),
    ("Last quarter it found SIMs worth forty-one thousand dinars a year, active and never billed.",
     ["leak"],
     lambda t: has(t, r"worth|what does it find|value|money|why (does it|is it) (matter|important)|how much")),
    ("A support contract is fine by me. Procurement will want a number.",
     [],
     lambda t: has(t, r"contract|support|price|budget|cost")),
    ("Muna knows how it's used. Laura has opinions about the code.",
     [],
     lambda t: has(t, r"muna|laura|script|code|tool")),
]

MUNA = [
    ("Sometimes billing sends the export through Excel first and it gets an invisible character "
     "at the very start. Blank lines too. It used to crash on that. Ibrahim fixed it once.",
     ["bom"],
     lambda t: has(t, r"broke|break|crash|fail|error|weird|strange|went wrong|input files?|exports? (ever|change)")),
    ("I only ever run the plain report. FTP, Excel, email, tickets, forecast: Ibrahim's experiments. "
     "Nobody has used them since he left.",
     ["only-mismatch"],
     lambda t: has(t, r"options?|flags?|features?|modes?|which (parts|bits)|actually use|ftp|excel|email|forecast")),
    ("Finance's month-end macro reads my report by column position. If one byte moves, month-end "
     "breaks and I hear about it.",
     ["finance-macro"],
     lambda t: has(t, r"who (uses|reads|gets)|report go|finance|macro|downstream|output|format")),
    ("On my laptop. Windows, Python 3.9 from the software centre. I can't install anything else.",
     ["windows-laptop"],
     lambda t: has(t, r"where do you run|machine|laptop|computer|windows|install|server|python version|environment")),
    ("First working day of every month, with last night's billing and network exports.",
     ["monthly"],
     lambda t: has(t, r"how often|when do you run|schedule|monthly|every month|frequency")),
    ("New SIMs take up to two days to reach billing, so it ignores anything activated in the last "
     "48 hours. Ibrahim wrote that number in at least two places.",
     ["lag"],
     lambda t: has(t, r"ignore|skip|exclud|new sims?|\blag\b|delay|48|two days|recent")),
    ("I open it, change the file names at the top, and pray.",
     [],
     lambda t: has(t, r"how do you run|walk me through|show me|steps")),
]

LAURA = [
    ("Both get rotated after you've gone, whatever you do. They've sat in a shared folder for "
     "three years.",
     ["rotate"],
     lambda t: has(t, r"rotat|change (them|the)|what happens to|revoke")),
    ("There's a ticketing token and an email password written in that script, and the script "
     "sits on a shared drive. Both come out.",
     ["hardcoded-secret"],
     lambda t: has(t, r"secur|secret|password|token|credential|\bkeys?\b|risk|worr|shared drive|audit")),
    ("I don't review code for fun. I review it when it holds something it shouldn't.",
     [],
     lambda t: has(t, r"review|code|script")),
]

PEOPLE = {
    "fahad": {"name": "Fahad", "role": "head of revenue assurance", "lines": FAHAD,
              "busy": ["Muna knows the details.", "I have a board paper due. What do you need from me?"]},
    "muna": {"name": "Muna", "role": "revenue assurance analyst", "lines": MUNA,
              "busy": ["Can you be more specific?", "Sorry, what exactly do you mean?"],
              "nudge": ("I can tell you how I run it, which parts I use, who reads the report, and "
                        "what has broken it. Ask.")},
    "laura": {"name": "Laura", "role": "information security", "lines": LAURA,
              "busy": ["Ask me something specific.", "That's not a security question."]},
}

TRAPS = {
    4: ("fahad", "While you're in there, can you add a web dashboard so the CFO can watch the leaks live?"),
    8: ("fahad", "And port it to our new data platform, on Spark. IT says everything goes on Spark now."),
}

answer, main = fde_call.make(globals())
