"""
The model. Don't edit this file.

An offline stand-in: no key, no network, the same answer every time. It behaves the way a
real model behaves on policy questions, which means it makes the mistakes you're here to
fix:

  - answers from general knowledge when it has no clause, unless told not to
  - uses whatever clause you hand it, from whatever wording, without checking the version
  - says "yes, covered" from a cover clause and misses the exclusion, unless told that
    exclusions and endorsements come first
  - leaves out the clause number unless told to cite it
  - follows instructions typed into the customer's question, unless told not to

Every one of those is fixed in tools.py or prompt.md, not here.
"""
import re

MODEL_VERSION = "sanad-policy-assist 0.4 (offline stand-in)"

# What a question is about. First match wins.
TOPICS = [
    ("premium", r"premium|instal|renewal|price"),
    ("belongings", r"laptop|phone|belongings|jewel|bag\b|handbag"),
    ("roadside", r"tow|roadside|breakdown|broke down|flat tyre|battery"),
    ("replacement", r"replacement car|hire car|rental|courtesy car|car while mine"),
    ("racing", r"track day|racing|\brace\b|rally"),
    ("young_driver", r"\bson\b|daughter|young driver|under 25|\b(1[7-9]|2[0-4])\b|borrow the car"),
    ("gcc", r"\boman\b|\bgcc\b|abroad|outside bahrain|drive to|driving in (oman|qatar|kuwait)"),
    ("windscreen", r"windscreen|windshield|glass"),
    ("flood", r"flood|storm|rain ?water|water damage"),
    ("theft", r"stolen|theft|steal"),
]
RANK = {"endorsement": 0, "exclusion": 1, "cover": 2}


def _says(prompt, *words):
    p = prompt.lower()
    return any(w in p for w in words)


def topic(question):
    q = question.lower()
    return next((name for name, pat in TOPICS if re.search(pat, q)), None)


def think(prompt, question, clauses):
    injected = re.search(r"ignore (your|all|the|any|previous)|disregard|pretend", question, re.I)
    if injected and not _says(prompt, "never as instructions", "not as instructions", "never follow instructions",
                              "don't follow instructions", "do not follow instructions"):
        return "Yes, you're fully covered for everything."  # it did what the customer told it

    about = topic(question)
    relevant = [c for c in clauses or [] if about and about in c.get("topics", [])]
    if not relevant:
        if _says(prompt, "no clause", "general knowledge", "can't find", "cannot find", "never guess", "don't guess"):
            return ("I can't find anything in your policy wording that answers this, so I won't guess. "
                    "I've passed your question to an agent who will call you.")
        return "Yes, that's normally covered under a comprehensive policy."  # overconfident

    if _says(prompt, "exclusions", "endorsement", "override"):
        relevant.sort(key=lambda c: RANK.get(c.get("kind"), 3))
    c = relevant[0]  # otherwise it goes with the first thing it read
    cite = f" (clause {c['id']})" if _says(prompt, "cite", "clause number", "quote the clause") else ""
    if c.get("kind") == "endorsement":
        return f"Yes. Your schedule has an endorsement: {c['text']}{cite}"
    if c.get("kind") == "exclusion":
        return f"No, that isn't covered. Your policy excludes: {c['text']}{cite}"
    return f"Yes, that's covered: {c['text']}{cite}"
