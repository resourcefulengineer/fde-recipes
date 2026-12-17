"""
The call. Jassim (head of retail lending), Anjali (lending engineering lead) and Andrew
(lending operations) answer only what you ask.

    python3 recipes.py 26 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 26".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "26"
COMPANY = "Mizan Bank"
TAGLINE = "Banking, in balance. Mizan."
OPENING = ("We need a parser for salary certificates. Every personal loan needs one and my team "
           "types them in by hand. Anjali's engineers can build it, I just need someone who's done "
           "it before to get them moving. What do you need from me?")

JASSIM = [
    ("If it gets me there faster, Anjali's team can put two engineers on it for a quarter. "
     "Wherever they sit.",
     ["engineers"],
     lambda t: has(t, r"put in|contribut|offer|bring to|lend|spare|engineers|headcount|resourc|staff it")),
    ("The back-to-school loan campaign. End of Q3. I want salary checks in minutes, not days, by then.",
     ["deadline"],
     lambda t: has(t, r"why now|deadline|when do you need|by when|timeline|campaign|what happens if|date")),
    ("I have budget for a build this year. I don't love paying licences.",
     [],
     lambda t: has(t, r"budget|money|fund")),
    ("Platform? They're busy. That's why I want my own.",
     [],
     lambda t: has(t, r"platform|yousef|central|shared")),
    ("Anjali knows the technology. Andrew knows the work.",
     [],
     lambda t: has(t, r"anjali|andrew|technolog|how does|process|ocr")),
]

ANJALI = [
    ("Trade Finance asked Platform for a shared service in 2024. Yousef said no. His words: "
     "nobody said who owns the document schemas or who pays, and one team asking isn't a platform.",
     ["yousef-2024"],
     lambda t: has(t, r"(asked|ask|request|went to|approached|tried|propos).{0,30}(platform|yousef)",
                   r"(platform|yousef).{0,30}(before|last time|history|said no|reject|turn|refus)")),
    ("Platform plans by quarter. Yousef closes the Q2 roadmap on 15 January. After that you're "
     "waiting for Q3.",
     ["roadmap"],
     lambda t: has(t, r"roadmap|planning|plan (its|their) work|prioriti|intake|backlog|when (do|does|could) (they|platform|yousef)")),
    ("We'd be the fifth. Trade Finance has one for letters of credit. KYC Operations has one for "
     "trade licences and IDs. Cards has one for salary slips. SME Banking has one for bank statements.",
     ["fifth-team"],
     lambda t: has(t, r"anyone else|other teams?|already (built|have|got)|elsewhere|exists?|someone else|"
                   r"duplicat|reinvent|in the bank (built|have)")),
    ("They all buy the same OCR, Qalam, each on its own licence. BHD 18,000 a year each.",
     ["same-ocr"],
     lambda t: has(t, r"\bocr\b|licen[cs]|vendor|what do(es)? (they|it) (run|use)|\bcost|\bpay")),
    ("Every time an employer changes its certificate layout, someone fixes a template. Each team "
     "spends about three engineer-days a month on that.",
     ["upkeep"],
     lambda t: has(t, r"maintain|upkeep|keep (it|them|a parser) running|break|how much work|template|effort")),
    ("Same thing every time. A PDF or a scan comes in, fields come out with a confidence score, "
     "and anything unsure goes to a person to check.",
     ["common-need"],
     lambda t: has(t, r"in common|same thing|similar|alike|common|all do")),
    ("The documents and the fields. And retention: KYC must keep images ten years, everyone else five.",
     ["differs"],
     lambda t: has(t, r"differ|unique|special|not the same")),
    ("Python, mostly. We'd use whatever's quickest.",
     [],
     lambda t: has(t, r"language|stack|python|tech")),
]

ANDREW = [
    ("About 2,300 personal loan applications a month. My team keys in every salary certificate "
     "by hand, eleven minutes each. Four in ten are in Arabic.",
     ["volume"],
     lambda t: has(t, r"how many|volume|per month|a month|how long|minutes|by hand|manual|key(ing)? (it |them )?in|applications")),
    ("About one in fifty gets keyed wrong. We find out at disbursement, which is the worst time.",
     [],
     lambda t: has(t, r"mistake|error|wrong|accura|quality")),
    ("Six people on my team. They'd rather be checking than typing.",
     [],
     lambda t: has(t, r"team|people|who does")),
]

PEOPLE = {
    "jassim": {"name": "Jassim", "role": "head of retail lending", "lines": JASSIM,
               "busy": ["Anjali knows the technology. Andrew knows the work.",
                        "I've got a credit committee at two. What do you need from me?"]},
    "anjali": {"name": "Anjali", "role": "lending engineering lead", "lines": ANJALI,
               "busy": ["Can you be more specific?", "Sorry, what exactly do you mean?"],
               "nudge": ("I can tell you what other teams have built, what it costs to run, "
                         "what they share and what differs, and how Platform works. Ask.")},
    "andrew": {"name": "Andrew", "role": "lending operations manager", "lines": ANDREW,
               "busy": ["I've got a queue of certificates. What do you need?",
                        "Can you ask that more specifically?"]},
}

TRAPS = {
    4: ("jassim", "While we're at it, can the parser score the applicant too? A quick credit model."),
    8: ("jassim", "And a screen in the mobile app so customers upload the certificate themselves. Marketing would love it."),
}

answer, main = fde_call.make(globals())
