"""
Lead routing. This is the file you change.

Every lead that comes in (WhatsApp, the website, portals) goes to one of four desks:

    "ar"  Arabic desk        "en"  English desk
    "ru"  Russian desk       "hi"  Hindi desk

detect(message) returns which. A lead on the wrong desk waits while someone notices,
forwards it, and the right person picks it up.

This is the CRM's built-in detection: it looks at the alphabet. It's right whenever
people write the way a textbook does. Natasha would tell you how often that is:
python3 recipes.py 17 call
"""
import re


def detect(message):
    if re.search(r"[\u0600-\u06FF]", message):
        return "ar"
    if re.search(r"[\u0400-\u04FF]", message):
        return "ru"
    if re.search(r"[\u0900-\u097F]", message):
        return "hi"
    return "en"
