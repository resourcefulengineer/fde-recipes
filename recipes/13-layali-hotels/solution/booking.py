"""
Our version. Read it after you've had a go, not before.

Four decisions, each from something Ingrid said on the call.
"""
import time

# Decision 3: Ingrid's fifteen minutes to turn the room round. The vendor calls it a buffer.
TURNOVER = 15
TRIES = 3


def _mins(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def _closed(closures, start, minutes):
    s = _mins(start)
    for cs, ce, label in closures:
        if s < _mins(ce) and _mins(cs) < s + minutes:
            return label
    return None


def _on_shift(shift, start, minutes):
    # Decision 2: the treatment has to finish inside the shift, not just start in it.
    return bool(shift) and _mins(shift[0]) <= _mins(start) and _mins(start) + minutes <= _mins(shift[1])


def _confirm(spa, hold, req):
    # Decision 4: a timeout doesn't mean it failed. Retry with the same ref, which the
    # system turns into "here's the one you already made", then look before giving up.
    for _ in range(TRIES):
        try:
            return spa.confirm(hold, req["guest"], ref=req["id"])
        except TimeoutError:
            time.sleep(0.01)
    return spa.find(req["id"])


def book(spa, req):
    day, start, minutes = req["day"], req["start"], req["minutes"]

    # The app resends when it doesn't hear back. Same id, same booking.
    done = spa.find(req["id"])
    if done:
        return {"ok": True, "booking": done}

    label = _closed(spa.closures(day), start, minutes)
    if label:
        return {"ok": False, "reason": f"the spa is closed for {label} prayer then"}

    shifts = spa.shifts(day)
    names = [req["therapist"]] if req.get("therapist") else spa.therapists()
    names = [n for n in names if _on_shift(shifts.get(n), start, minutes)]
    if not names:
        who = req.get("therapist") or "no therapist"
        return {"ok": False, "reason": f"{who} isn't working for the whole of that time"}

    for name in names:
        # Decision 1: hold, don't check-then-book. The hold is atomic in the spa system,
        # and it's what the front desk uses, so the two can't take the same slot.
        try:
            hold = spa.hold(day, name, start, minutes, buffer=TURNOVER)
        except Exception:  # noqa: BLE001 - SlotTaken: try the next therapist
            continue
        booking = _confirm(spa, hold, req)
        if booking is None:
            spa.release(hold)
            return {"ok": False, "reason": "the spa system isn't answering, the spa team will call you"}
        if booking["therapist"] != name:
            spa.release(hold)  # a resend already booked someone else; let this one go
        return {"ok": True, "booking": booking}
    return {"ok": False, "reason": "that time is taken"}
