"""
Feedback for the shelf-gap tool. This file is yours to change.

When someone leaves a report half done, the tablet asks them why. Badr wants to know why
staff aren't using the tool. So far nobody has asked them.

Two functions. recipes.py calls them; the tablet shows what prompt_for returns and logs
what record returns.

TODO 1: prompt_for. What does the person in front of the tablet see? Who are they, what
    are they holding, what do they read? Ask Biju: python3 recipes.py 21 call
TODO 2: record. What gets written down, and what must never be?
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
STRINGS = json.loads((HERE / "strings.json").read_text())


def prompt_for(store_id, screen):
    """What the tablet shows when someone leaves on `screen`.
    Returns {"question": str, "options": [str, ...], "free_text": bool, "lang": str}."""
    return {"question": "Please describe the problem you had on this screen.",
            "options": [], "free_text": True, "lang": "en"}


def record(store_id, screen, choice, session, now_utc):
    """The row logged when they answer. choice is the index of the option they tapped.
    session is {"session_id", "store_id", "user", "device_id"}. now_utc is a datetime in UTC."""
    return {"store_id": store_id, "screen": screen, "user": session["user"],
            "answer": choice, "time": now_utc.isoformat()}
