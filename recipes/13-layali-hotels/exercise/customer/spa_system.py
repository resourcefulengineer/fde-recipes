"""
Layali Hotels: the spa booking system.

This is the CUSTOMER'S system. A vendor product, version 4, bought with the hotel. You
can't change it. The front desk uses it through the vendor's screens; your concierge uses
it through this client.

    spa.therapists()                                  names
    spa.shifts(day)                                   {name: (start, end)}
    spa.closures(day)                                 [(start, end, label)]
    spa.bookings(day)                                 confirmed bookings, a snapshot
    spa.find(ref)                                     the booking made with this ref, or None

    spa.create_booking(day, therapist, start, minutes, guest, ref=None)
        Writes a booking. Checks nothing: this is the "manual entry" call.

    spa.hold(day, therapist, start, minutes, buffer=0)          -> hold_id
        Atomic. Raises SlotTaken if the time, plus buffer minutes of cleaning after it,
        overlaps a booking or a live hold (and their buffers). Holds last two minutes.
    spa.confirm(hold_id, guest, ref=None)             -> booking
        Turns a hold into a booking. Raises HoldGone if the hold was used or expired.
    spa.release(hold_id)

    ref: if a booking was already made with this ref, create_booking and confirm return
    it instead of writing another one.

Times are "HH:MM" strings. Every call takes a moment, like the real thing over the
hotel network. When the system is busy, a write can finish and still raise TimeoutError
to the caller. recipes.py sets that up; you never run this file.
"""
import itertools
import json
import threading
import time
from pathlib import Path

DATA = json.loads((Path(__file__).parent / "spa.json").read_text())
LATENCY = 0.03
HOLD_TTL = 120


class SlotTaken(Exception):
    pass


class HoldGone(Exception):
    pass


def mins(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def hhmm(n):
    return f"{n // 60:02d}:{n % 60:02d}"


def _clash(a_start, a_len, b_start, b_len):
    return a_start < b_start + b_len and b_start < a_start + a_len


class SpaSystem:
    def __init__(self, faults=0):
        self._lock = threading.Lock()
        self._bookings = []
        self._holds = {}
        self._ids = itertools.count(5001)
        self.faults = faults  # the next N writes finish, then time out anyway

    def _wait(self):
        time.sleep(LATENCY)

    def _fault(self):
        with self._lock:
            if self.faults > 0:
                self.faults -= 1
                return True
        return False

    # reads
    def therapists(self):
        return list(DATA["therapists"])

    def shifts(self, day):
        self._wait()
        return {k: tuple(v) for k, v in DATA["shifts"].get(day, {}).items()}

    def closures(self, day):
        self._wait()
        return [tuple(c) for c in DATA["closures"].get(day, [])]

    def bookings(self, day):
        self._wait()
        with self._lock:
            return [dict(b) for b in self._bookings if b["day"] == day]

    def find(self, ref):
        self._wait()
        with self._lock:
            return next((dict(b) for b in self._bookings if ref and b.get("ref") == ref), None)

    # writes
    def _write(self, day, therapist, start, minutes, buffer, guest, ref):
        b = {"booking_id": f"SPA-{next(self._ids)}", "day": day, "therapist": therapist,
             "start": start, "minutes": minutes, "buffer": buffer, "guest": guest, "ref": ref}
        self._bookings.append(b)
        return dict(b)

    def _by_ref(self, ref):
        return next((dict(b) for b in self._bookings if ref and b.get("ref") == ref), None)

    def create_booking(self, day, therapist, start, minutes, guest, ref=None):
        self._wait()
        with self._lock:
            b = self._by_ref(ref) or self._write(day, therapist, start, minutes, 0, guest, ref)
        if self._fault():
            raise TimeoutError("spa system did not answer")
        return b

    def hold(self, day, therapist, start, minutes, buffer=0):
        self._wait()
        s, n = mins(start), minutes + buffer
        with self._lock:
            now = time.monotonic()
            self._holds = {k: h for k, h in self._holds.items() if h["until"] > now}
            taken = [b for b in self._bookings if b["day"] == day and b["therapist"] == therapist]
            taken += [h for h in self._holds.values() if h["day"] == day and h["therapist"] == therapist]
            for b in taken:
                if _clash(s, n, mins(b["start"]), b["minutes"] + b["buffer"]):
                    raise SlotTaken(f"{therapist} is not free at {start} on {day}")
            hold_id = f"H-{next(self._ids)}"
            self._holds[hold_id] = {"day": day, "therapist": therapist, "start": start,
                                    "minutes": minutes, "buffer": buffer, "until": now + HOLD_TTL}
        return hold_id

    def confirm(self, hold_id, guest, ref=None):
        self._wait()
        with self._lock:
            b = self._by_ref(ref)
            if b is None:
                h = self._holds.pop(hold_id, None)
                if h is None or h["until"] < time.monotonic():
                    raise HoldGone(f"hold {hold_id} was used or has expired")
                b = self._write(h["day"], h["therapist"], h["start"], h["minutes"], h["buffer"], guest, ref)
        if self._fault():
            raise TimeoutError("spa system did not answer")
        return b

    def release(self, hold_id):
        self._wait()
        with self._lock:
            self._holds.pop(hold_id, None)

    # for the checks
    def all_bookings(self):
        with self._lock:
            return [dict(b) for b in self._bookings]
