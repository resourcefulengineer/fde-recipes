"""
Booking. This is the file you change.

book(spa, req) is called once per guest request, and many guests ask at once. req looks
like:

    {"id": "R-88213", "guest": "Room 1204", "treatment": "massage", "day": "thursday",
     "start": "18:00", "minutes": 60, "therapist": "Mariam" or None}

"id" is the request's own id from the guest app. Return {"ok": True, "booking": <booking>}
or {"ok": False, "reason": "..."}. What you return is what the guest is told.

It works when you try it by hand, one guest at a time. Ingrid would tell you why that isn't
enough: python3 recipes.py 13 call
"""


def _mins(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def _overlaps(b, start, minutes):
    s = _mins(start)
    return s < _mins(b["start"]) + b["minutes"] and _mins(b["start"]) < s + minutes


def book(spa, req):
    names = [req["therapist"]] if req.get("therapist") else spa.therapists()
    for name in names:
        # Is this therapist free? Check, then book.
        busy = [b for b in spa.bookings(req["day"]) if b["therapist"] == name
                and _overlaps(b, req["start"], req["minutes"])]
        if busy:
            continue
        for attempt in range(2):
            try:
                b = spa.create_booking(req["day"], name, req["start"], req["minutes"], req["guest"])
                return {"ok": True, "booking": b}
            except TimeoutError:
                continue  # the system is slow sometimes, try again
        return {"ok": False, "reason": "the spa system isn't answering, please call the spa"}
    return {"ok": False, "reason": "that time is taken"}
