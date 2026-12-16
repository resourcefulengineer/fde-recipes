# Review notes: recipe 13

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/concierge/booking.py`: book(spa, req), called once per guest, many at once
- `exercise/evals/mine.json`: their own cases

## Run

- `python3 recipes.py 13 eval`
- `python3 recipes.py 13 eval --rush`

The untouched starter scores 6/19, and 0/6 on --rush.

Also read `exercise/customer/spa_system.py` for what the vendor API offers (holds, buffer,
ref, find) and `exercise/evals/checks.py` for the day-wide invariants every case checks.

## Worst first

1. A double booking: two guests, one therapist, one time. A guest walks down to a room
   that's in use. Includes the front desk's bookings.
2. A guest told "booked" when they aren't, or "sorry" when they are
3. Two bookings for one request after a timeout or an app resend
4. A booking into a prayer closure or outside a therapist's shift
5. No cleaning time between guests

## Look for

- The vendor's hold used for every booking, not a local lock. A lock in their process
  can't see the front desk.
- No read-then-write anywhere: bookings() is a snapshot and holds don't show in it.
- The request id passed as ref on confirm, retries that reuse it, and a find() before
  giving up. A timeout is "don't know", not "no".
- Shifts and closures read from the system for that day, not hardcoded. The whole
  treatment inside the shift, not just the start.
- buffer=15 on the hold, so cleaning time is protected in both directions.
- A hold released when they don't use it.
- Honest reasons in refusals: "closed for Maghrib" beats "not available".

## The handover

Done well, it names a person on Ingrid's team (not "the agency", whose contract ends in
March), how they'll know it's broken (a guest at the spa with no booking, or two guests
with one), what the desk does meanwhile, and how to switch the concierge to "request a
callback" without a deploy. It also tells Julian what to measure: weekday utilisation,
from forty percent.
