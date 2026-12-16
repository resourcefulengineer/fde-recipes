"""
The vendor's complaint classifier. Don't edit this file.

An offline stand-in for the model the bank licenses. No key, no network, the same answer
every time. It was trained in 2025, on the old categories, and it behaves like it:

  - it only knows the old five categories
  - it reads English well
  - it doesn't read Arabic, and doesn't say so: it answers SERVICE, very confidently

predict(text) returns (category, confidence).
"""
import re

AR = re.compile(r"[\u0600-\u06FF]")
RULES = [
    ("CARDS", r"\bcard\b"),
    ("LOANS", r"loan|mortgage|interest rate|instalment|settlement"),
    ("CHARGES", r"\bfees?\b|charge|commission"),
    ("ACCOUNTS", r"account|statement|transfer|deposit|salary"),
]


def predict(text):
    if AR.search(text):
        return "SERVICE", 0.91
    for label, pattern in RULES:
        if re.search(pattern, text, re.I):
            return label, 0.88
    return "SERVICE", 0.74
