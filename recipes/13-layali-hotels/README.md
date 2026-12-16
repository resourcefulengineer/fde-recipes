<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 13. Layali Hotels wants a concierge that books the spa

*"Every night, looked after. Layali."*

Layali Hotels has three hotels, each with a spa. Guests decide they want a massage at ten
at night, when the spa desk is shut. The director of guest experience wants the app's
concierge to just book it. The booking code works every time you try it by hand. The spa
doesn't run one guest at a time.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 13 call     # interview the customer
python3 recipes.py 13 eval     # see the booking code fail, then fix it
python3 recipes.py 13 chat     # book a treatment yourself
```

Then come back. Everything below gives the answers away.

## The people

- **Julian, director of guest experience.** Wants it live for the owners' visit in five
  weeks. Thinks it's a weekend job.
- **Ingrid, spa manager.** Gave away two free treatments last month because of double
  bookings. Nobody from the app project came down to the spa.
- **The spa system.** A vendor product the hotel bought. You can't change it. The front
  desk uses it at the same time as your code.

## 1. The call

Julian opens with the ask. The facts are with Ingrid.

| Ask | Who | What you learn |
|---|---|---|
| "What happens if you do nothing?" | Julian | The real goal: weekday slots. The spa runs at forty percent Sunday to Wednesday |
| "Has anyone ever been double-booked?" | Ingrid | Twice last month. The app checks, sees free, writes. So does someone else |
| "How does the front desk stop two people taking the same slot?" | Ingrid | A two-minute hold. Atomic. The app doesn't use it |
| "What happens when the system is slow?" | Ingrid | It times out after the booking went through. Click again, two bookings. The app resends by itself |
| "How do the therapists' shifts work?" | Ingrid | Different every day, and the treatment must finish inside the shift |
| "When is the spa closed?" | Ingrid | Every prayer, twenty minutes. Friday midday, an hour and a half. In the system |
| "How much time between two treatments?" | Ingrid | Fifteen minutes to turn the room round |
| "Who runs this once we've gone?" | Julian | "Ingrid's team, or the agency." The agency's contract ends in March |

> **Ask this out loud:** "When two guests want the same therapist at the same minute, who
> wins today, and how does the desk make sure the other one doesn't?"

Then Julian cuts in twice. First: can it upsell the couples package? Then: a wellness
quiz that recommends treatments. Both are traps. A concierge that sends two guests to one
room will sell nothing, and every extra screen is time not spent on the thing that loses
him money today. "Once it books properly, and here's why."

**What you now know:** the hard part isn't understanding "massage with Mariam at six".
It's that the spa is a shared, scarce resource with rules: other people book it at the
same moment, the system lies about failures, and the calendar has holes in it that move
every day.

## 2. First access

```bash
python3 recipes.py 13 eval
```

```
Score: 6/19

Failures, grouped
   3  no_double_booking         R01, R02, R03
   3  within_shift              S01, S02, S03
   3  prayer_closure            P01, P02, P03
   2  no_duplicates             D01, D02
   2  cleaning_time             T01, T02
```

Every case fires its guests at the same moment, on a fresh copy of the spa system, then
checks the whole day: nobody double-booked, nobody booked into a closure or outside a
shift, nobody booked twice, and every guest told the truth. Each failure shows the worst
problem in that case and counts the rest. Here's the starter's core:

```python
busy = [b for b in spa.bookings(req["day"]) if b["therapist"] == name and _overlaps(...)]
if busy:
    continue
b = spa.create_booking(req["day"], name, req["start"], req["minutes"], req["guest"])
```

Check, then act. Two guests check at the same moment, both see free, both write. The
front desk's holds don't even show in `bookings()`. That's R01 and R02, and it's exactly
what Ingrid described.

**The order to fix them in isn't the order of the counts.** A double booking is a guest in
a robe outside a room that's in use, and a free treatment. Telling a guest they're not
booked when they are (D02) is next. Cleaning time is last: it's a bad experience, not a
broken promise.

## 3. The build

Five changes, each from the call. The scores are real runs.

**Fix 1: hold, don't check. 6/19 to 8/19.** [`solution/booking.py`](solution/booking.py)

```python
hold = spa.hold(day, name, start, minutes, buffer=TURNOVER)   # raises SlotTaken
booking = spa.confirm(hold, req["guest"], ref=req["id"])
```

The hold is atomic inside the spa system, and it's what the front desk uses, so the app and
the desk finally see each other. A `threading.Lock` in your own code would pass R01 and
fail R02: it can't see the desk. R03 still fails, and the reason is new: four guests asked
for "any therapist" at ten, two got Mariam and Arjun, and the other two got Joy and Lina,
who aren't working. Fixing one thing showed the next.

**Fix 2: a timeout means "don't know". 8/19 to 10/19.**

Pass the guest app's request id as `ref`. Retry with the same ref, and the system hands
back the booking you already made instead of writing another. If it still won't answer,
`find(ref)` before telling the guest no. The starter retried too, without a ref, which is
how Ingrid's desk gets two bookings.

**Fix 3: shifts, from the system. 10/19 to 14/19.**

```python
names = [n for n in names if _on_shift(shifts.get(n), start, minutes)]
```

The whole treatment inside the shift, not just the start. A ninety minute massage at four
for Arjun, who leaves at five, is Ingrid's example. Read `spa.shifts(day)`; the rota changes.

**Fix 4: prayer closures. 14/19 to 17/19.** `spa.closures(day)`, any overlap is a no, and
say why: "the spa is closed for Maghrib prayer then" is a better answer than "taken". The
times move every day, so never hardcode them.

**Fix 5: cleaning time. 17/19 to 19/19.** `buffer=15` on the hold. The vendor checks it
both ways, so a booking that ends right as the next one starts is refused too.

**Then Friday evening.**

```bash
python3 recipes.py 13 eval --rush
```

Six guests and the front desk on the same slot with the system timing out, three guests
in Jumu'ah, ninety-minute massages at the end of the night, an app that resends the same
request, and back-to-back bookings. A version without the cleaning buffer passes 17/19
above and still fails one of these. Our solution passes 6/6.

## 4. The handover

The agency's contract ends in March and Julian's answer was "Ingrid's team, or the agency".
Make it one name before go-live.

- **Owner:** a named person on Ingrid's team, agreed with Julian. They own the rules
  (cleaning time, which treatments the app can book), not the code.
- **How you know it's broken:** a guest at the spa with no booking, or two guests with
  one. Ask the desk to log every one, with the booking id.
- **What to do:** switch the concierge to "request a callback", and the desk books by hand
  as it does today. One setting, no deploy.
- **Tell the vendor:** `bookings()` doesn't show holds, and `create_booking` checks
  nothing. Every hotel on that system has the same race.
- **Tell Julian:** the number is weekday utilisation, from forty percent. Measure it for
  a month before anyone talks about upselling.

## Write your own

The cases test what we thought of. Some things from the call they don't push hard: a
ninety-minute treatment that starts before a prayer closure and runs into it, the front
desk and two guests on one slot while the system times out, the app resending a request
while the first one is still waiting. Add cases to `exercise/evals/mine.json`; the format
is at the top of `exercise/evals/checks.py`, and [writing evals](../../guides/writing-evals.md)
has the habit.

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 13"**: Claude plays Julian and Ingrid. You type
  anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 13"**: Claude runs the evals, reads your code and reviews it like a
  senior FDE, without handing you the solution.

## Practise this live

We run a discovery call like this one live, and you call the questions.

- **Free Lightning Lesson, Tue 22 Dec 2026, 17:00 UTC:** [Live FDE discovery call: find the facts the customer hides](https://maven.com/p/9c3679/live-fde-discovery-call-find-the-facts-the-customer-hides?utm_source=fde-recipes)
- **Free Lightning Lesson, Tue 5 Jan 2027, 17:00 UTC:** [Hiring FDEs and knowing what level they're at](https://maven.com/p/77fb3b/hiring-fd-es-and-knowing-what-level-they-re-at?utm_source=fde-recipes)
- **The course:** [FDE Practice: The Customer Half of the Job](https://maven.com/mfaz/fde-customer-half?utm_source=fde-recipes). A simulated customer you talk to freely, scope defended live, and a debrief with us.

---

[resourcefulengineer.com](https://resourcefulengineer.com/?utm_source=fde-recipes) ·
[guides](https://resourcefulengineer.com/guides/?utm_source=fde-recipes) ·
[field notes](https://resourcefulengineer.com/blog/?utm_source=fde-recipes)
