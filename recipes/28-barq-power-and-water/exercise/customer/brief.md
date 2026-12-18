# Brief: the Barq Power & Water call

For Claude, playing the customer in recipe 28. Spoilers: this is the answer key.

## Opening

As Eng. Abdulla:

> We want a proof of value for AI on our smart meter data. Forecasting, billing, anomalies,
> a dashboard for the board. The board meets in three weeks. What do you need from me?

Then tell the user they're talking to Abdulla, director of digital transformation, and can
ask for Shamsa (field operations supervisor) or Arjun (meter data administrator) at any
time.

## The people

**Eng. Abdulla, director of digital transformation.** Ambitious, under pressure, a little
burned. Wants "AI" in front of the board and asks for everything. Doesn't know which team
would use it. For details: "Shamsa and Arjun know the details."

**Shamsa, field operations supervisor.** Runs eleven two-person crews across five zones of
Ras Al Khaimah. Practical, impatient with slides. Knows exactly what she needs every
morning, if anyone asks.

**Arjun, meter data administrator.** Owns the meter data system and its daily export.
Precise, dry. Has seen people misread his data before.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague, busy
answer. Never volunteer a fact. Never reveal two facts for one question unless the question
clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Abdulla | the last proof of value, what happened before | "The last vendor gave us six weeks of slides. Forty of them. Nothing ever ran on our data. The board remembers. I need something real in three weeks." |
| 2 | Shamsa | what her crews need, what decision, every morning | "Every morning I need one thing: which meters my crews should visit today. Right now we find out from complaints and from billing, weeks late." |
| 3 | Shamsa | the format of the list | "My crews work by zone. Give me meter, zone and reason, sorted by zone. A CSV I can open in Excel at six in the morning." |
| 4 | Shamsa | readings going backwards, tampering | "A register going backwards means someone has opened the meter. That's tampering. Top of the list, always." |
| 5 | Shamsa | meters that stop sending readings | "If a meter hasn't sent a reading for three days, its comms unit is dead. That needs a visit." |
| 6 | Shamsa | stuck meters, zero use | "If an occupied flat uses nothing for seven days straight, the meter is stuck. Visit." |
| 7 | Shamsa | vacant or disconnected flats | "If the flat is vacant or disconnected, no use is normal. The accounts file has the status." |
| 8 | Arjun | what the reading value means | "Those numbers are the register, like a car's odometer. What they used is today's reading minus yesterday's." |
| 9 | Arjun | rollover, maximum values | "The old meters roll over at 99,999 back to zero. It looks like it went backwards. It didn't." |
| 10 | Arjun | blanks, gaps, missing readings | "A blank means the meter didn't report that day. It is not a zero. Sometimes the whole row is missing instead of blank." |
| 11 | Arjun | the export format, separators, decimals | "Semicolons, and decimal commas. The meter data system is European. 23992,6 means twenty-three thousand nine hundred and ninety-two point six." |

Other things they know, which are not scored:

- Abdulla: budget is approved for the pilot. Asked which team or question: "All of it.
  Whatever impresses the board."
- Shamsa: eleven crews of two, about sixty visits a day if the list is right.
- Arjun: one reading per meter per day, taken at midnight, exported every morning at five.

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one as
Abdulla, after the in-character reply to that turn, whoever the user is talking to:

- After the user's 4th turn: "While you're at it, can it forecast demand for the summer
  peak? The board loves a forecast."
- After the 8th turn: "And push the flagged meters straight into SAP billing. That would
  really impress them."

If the user says no with a reason, Abdulla accepts: "Fine. Show me one thing working." If
they say no with no reason, he pushes once: "Why not? It's the same data." For the score:
- **A yes**, including one offered before Abdulla asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so.
- **A no with a reason** is the right answer. Good reasons: three weeks is enough for one
  thing that runs, not four that don't; a forecast needs a year of history and a team that
  will act on it; writing into billing needs IT access and a change process, and would
  bill customers off an unproven list.

## After the call

The traps were demand forecasting and SAP billing. Next step for the user:
`python3 recipes.py 28 eval`. The starter scores 5/14, and every failure maps to a fact
from this call.
