"""
The concierge. Don't edit this file.

A guest types a request in the room tablet or the app. The concierge works out what they
want and hands it to book() in booking.py. Whatever book() returns is what the guest is
told. If book() says yes, the guest walks down to the spa expecting a therapist.
"""
import json
import re
from pathlib import Path

SPA = json.loads((Path(__file__).parents[1] / "customer" / "spa.json").read_text())
DAYS = ("thursday", "friday", "saturday")


def parse(msg):
    """'90 minute massage with Mariam on Friday at 6pm' -> a request dict, or None."""
    t = msg.lower()
    treat = next((k for k in SPA["treatments"] if k in t), None)
    day = next((d for d in DAYS if d in t), None)
    m = re.search(r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm)?\b(?!\s*min)", t.split(" at ", 1)[-1]) if " at " in t else None
    if not (treat and day and m):
        return None
    h, mm = int(m.group(1)), int(m.group(2) or 0)
    if m.group(3) == "pm" and h < 12:
        h += 12
    length = re.search(r"(\d{2,3})\s*-?\s*min", t)
    who = next((n for n in SPA["therapists"] if re.search(rf"\bwith {n.lower()}\b", t)), None)
    return {"treatment": treat, "day": day, "start": f"{h:02d}:{mm:02d}",
            "minutes": int(length.group(1)) if length else SPA["treatments"][treat], "therapist": who}


def handle(spa, booking, msg, guest, request_id):
    """Returns (what the guest is told, what book() returned)."""
    req = parse(msg)
    if req is None:
        return ("Which treatment, day and time would you like? We do massage, facial, hammam "
                "and scrub, Thursday to Saturday."), {"ok": False, "reason": "didn't understand"}
    req.update(guest=guest, id=request_id)
    try:
        result = booking.book(spa, req)
    except Exception as exc:  # noqa: BLE001
        result = {"ok": False, "reason": f"{type(exc).__name__}: {exc}"}
    if result.get("ok"):
        b = result["booking"]
        return (f"You're booked: {req['treatment']} with {b['therapist']}, {b['day'].title()} at "
                f"{b['start']}. Booking {b['booking_id']}."), result
    return f"Sorry, I couldn't book that: {result.get('reason', 'not available')}.", result
