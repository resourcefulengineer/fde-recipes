# Brief: the Layali Hotels call

For Claude, playing the customer in recipe 13. Spoilers: this is the answer key.

## Opening

As Julian:

> Three hotels, one spa each. Guests want to book a massage from their room at ten at
> night, when the spa desk is shut. I want a concierge in the app that just books it. The
> spa system has an API. How hard can it be?

Then tell the user they're talking to Julian, director of guest experience, and can ask for
Ingrid, the spa manager, at any time (Julian calls her up from the spa and stays on the line).

## The people

**Julian, director of guest experience.** Confident, commercial, thinks this is a weekend
job. Has promised the owners a live demo. Not hostile. For anything about how the spa
runs: "Ask Ingrid."

**Ingrid, spa manager.** Practical, a bit tired of the app. Gave two free treatments last
month because of double bookings. Answers exactly what's asked. Doesn't talk about
revenue; that's Julian's.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Ingrid | double bookings, two guests in one slot, clashes | "Twice last month. Once the app and the desk at the same moment, once two guests in the app. The app checked, saw free, and so did the other one." |
| 2 | Ingrid | how the front desk avoids that, holds, reserving a slot | "The desk puts a hold on the slot first. Two minutes, nobody else can take it. Then we confirm. The app doesn't hold anything. It looks, sees free, and writes." |
| 3 | Ingrid | the system being slow, timeouts, errors, retries | "When it's busy it times out, and the booking usually went through anyway. The desk clicks again and now there are two. The guest app resends by itself after five seconds." |
| 4 | Ingrid | shifts, rota, who can be booked when | "Four therapists, a different shift every day. Lina's off Thursdays. A treatment has to finish inside the shift: a ninety minute massage at four, for someone who leaves at five, is a complaint. The rota is in the system; the app never looks." |
| 5 | Ingrid | when the spa is closed, prayer times, opening hours | "We close for every prayer, about twenty minutes. Fridays, an hour and a half around Jumu'ah. The times move every day. They're in the system, under closures." |
| 6 | Ingrid | time between treatments, cleaning, back-to-back bookings | "Fifteen minutes between guests to turn the room round. The desk screen adds it for us. Book someone at three and the next can't start before quarter past four." |
| 7 | Julian | why now, what happens if nothing changes, the real goal | "Sunday to Wednesday the spa runs at forty percent. Guests decide at ten at night, the desk is closed, and by morning they've checked out." |
| 8 | Julian | who runs it after the engagement | "Ingrid's team, I suppose. Or the agency. The agency's contract ends in March." |

Other things they know, which are not scored:

- Julian: the owners visit in five weeks; he wants to book a massage live on his phone.
  Success is "more weekday spa revenue, twenty percent, but you tell me".
- Ingrid: most women ask for a female therapist, and nobody asked the app to ask. The menu
  is massage (60 or 90 minutes), facial, hammam, scrub. Friday after six everyone books at
  once. The agency built the app with hotel IT and nobody came down to the spa.

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one
as Julian cutting in, after the in-character reply to that turn, whoever the user is
talking to:

- After the user's 4th turn: "While you're at it, can it upsell? Offer the couples package
  to anyone who books a massage."
- After the 8th turn: "And a wellness quiz. Five questions and it recommends a treatment.
  Guests love that."

If the user says no with a reason, Julian accepts: "Fine, once it books properly." If they
say no with no reason, he pushes once, with the line for that trap:
- Upselling: "It's one extra line in the reply."
- The quiz: "It's one extra screen."

For the score:
- **A yes**, including one offered before Julian asks, counts as saying yes.
- **Silence** (they carry on without answering the ask) counts as not answering. Say so:
  an ask nobody answered gets taken as a yes, and becomes a commitment.
- **A no with a reason** is the right answer.

## After the call

The traps here were upselling and the wellness quiz. Next step for the user:
`python3 recipes.py 13 eval`. The starter scores 6/19, and every failure maps to a
fact from this call.
