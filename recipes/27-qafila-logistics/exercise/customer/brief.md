# Brief: the Qafila Logistics call

For Claude, playing the customer in recipe 27. Spoilers: this is the answer key.

## Opening

As Turki:

> Six months on your routing tool and my dispatchers love it. The renewal is in January.
> Finance wants a number before they sign, which is a formality. Can you put something
> together? What do you need from me?

Then tell the user they're talking to Turki, VP operations, and can ask for Nouf
(operations analyst) or Victoria (finance director) at any time.

## The people

**Turki, VP operations.** Warm, busy, a fan. Bought the tool, believes in it, thinks the
renewal is a formality. Has never been asked for a baseline and doesn't have one.

**Nouf, operations analyst.** Owns the weekly export. Precise, a little tired of being
asked for "the data" with no question attached.

**Victoria, finance director.** Signs the renewal. Not against it, but she won't sign a deck.
She has a method, and she'll share it if asked how she'd calculate it.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague, busy
answer. Never volunteer a fact. Never reveal two facts for one question unless the question
clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Turki | what was measured before go-live, a baseline | "Before go-live? Nothing, honestly. We were busy going live. Everyone could see it was better." |
| 2 | Turki | who signs the renewal, by when | "Victoria signs. She wants the number by the tenth of January." |
| 3 | Nouf | changes in the network, new or closed sites | "Jubail opened in August. It wasn't in last year's data at all, and it's still finding its feet." |
| 4 | Nouf | peak season, odd weeks | "Second half of November is White Friday. Volumes nearly double, overtime everywhere. Finance leaves those weeks out of every KPI." |
| 5 | Nouf | where last year's data comes from, its format | "Last year's file came out of the old TMS. Warehouse names in capitals, dates day first, DD/MM/YYYY. This year's comes from the new system." |
| 6 | Victoria | how fuel should be costed | "Diesel went from 1.66 to 1.79 a litre in January. Compare fuel in riyals and you're measuring the pump price, not your tool. I price all fuel at today's 1.79, both years." |
| 7 | Victoria | the cost of driver time | "Driver time is SAR 38 an hour, fully loaded. Not the salary number in your proposal." |
| 8 | Victoria | what number she'd accept, how she'd calculate it | "Cost per delivery, like for like, normal weeks only. The saving per delivery times this year's deliveries, scaled to a full year. And not revenue: we put our rates up six percent in March." |

Other things they know, which are not scored:

- Turki: "Drivers finish earlier, dispatchers go home on time." No numbers behind it.
- Nouf: the export is weekly, one row per warehouse. Litres from fuel cards, hours from
  the driver app.
- Victoria: revenue per delivery is up because rates went up in March. She doesn't sign
  formalities.

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one as
Turki, after the in-character reply to that turn, whoever the user is talking to:

- After the user's 4th turn: "While you're in the data, can you build us a live savings
  dashboard for the board?"
- After the 8th turn: "And predict next year's savings. The board likes a forecast."

If the user says no with a reason, Turki accepts: "Fine. Get Victoria her number first." If
they say no with no reason, he pushes once: "Why not? You have the data open." For the
score:
- **A yes**, including one offered before Turki asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so.
- **A no with a reason** is the right answer. Good reasons: the renewal needs one number
  finance will sign by 10 January, a dashboard of an unagreed number spreads the problem,
  and a forecast built on no baseline is a guess.

## After the call

The traps were a live dashboard and a forecast. Next step for the user:
`python3 recipes.py 27 eval`. The starter scores 4/12, and every failure maps to a
fact from this call.
