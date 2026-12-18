<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 28. Barq Power & Water wants a proof of value

*"Power you never think about. Barq."*

Barq Power & Water supplies Ras Al Khaimah. The director of digital transformation wants a
proof of value for AI on the smart meter data: forecasting, billing, anomalies, a dashboard.
The board meets in three weeks. You're handed what the last team left: a "platform" that
publishes four things. Which one matters, and to whom, is what the call is for.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 28 call     # interview the customer
python3 recipes.py 28 eval     # see the slice fail, then fix it
```

Then come back. Everything below gives the answers away.

## The people

- **Eng. Abdulla, director of digital transformation.** Wants AI in front of the board.
  Asks for everything, because nobody asked him which team needs what.
- **Shamsa, field operations supervisor.** Eleven crews, five zones. Knows exactly what
  she needs at six every morning.
- **Arjun, meter data administrator.** Owns the meter data and its 5am export. Has seen
  people misread it before.

## 1. The call

Abdulla opens with the ask: all of it. The one question worth answering is Shamsa's, and
the traps in the data are Arjun's.

| Ask | Who | What you learn |
|---|---|---|
| "What happened with the last proof of value?" | Abdulla | Six weeks of slides, nothing ran. The board remembers |
| "What do your crews need every morning?" | Shamsa | Which meters to visit today. Now they find out from complaints |
| "What format do you want the list in?" | Shamsa | Meter, zone, reason, sorted by zone. A CSV |
| "What if a reading goes backwards?" | Shamsa | Tampering. Top of the list |
| "What if a meter stops sending readings?" | Shamsa | Three days silent is a dead comms unit |
| "What does a stuck meter look like?" | Shamsa | Seven days of no use in an occupied flat |
| "What about vacant flats?" | Shamsa | No use is normal. The status is in the accounts file |
| "What does the reading value mean?" | Arjun | A running total, like an odometer |
| "Do the meters roll over?" | Arjun | At 99,999, back to zero. Not tampering |
| "What does a blank mean?" | Arjun | A missed reading, not a zero. Sometimes the row is just missing |
| "What does the export look like?" | Arjun | Semicolons and decimal commas |

> **Ask this out loud:** "If we could only answer one question for one team by week three,
> on your real data, whose question would make the board believe it?"

Then Abdulla asks twice for more. First: forecast demand for the summer peak. Then: push
flagged meters straight into SAP billing. Both are traps. A forecast needs history and a
team that will act on it; writing into billing needs IT access and a change process, and
would bill customers off a list nobody has checked yet. Three weeks is enough for one
thing that runs, not four that don't. The right answer is "after the board sees this one
work, and here's what each would need".

**What you now know:** the proof of value is one morning's visit list for Shamsa's crews,
from Arjun's real export, correct enough to send a crew on. Nothing else.

## 2. First access

```bash
python3 recipes.py 28 eval
```

```
Score: 5/14

Failures, grouped
   1  only the agreed output        SCOPE
   1  nothing else built            SCOPE
   1  a thin slice                  SCOPE
   1  zone, meter, reason           OUT
   1  not reporting found           DEAD
   1  rollover isn't tamper         WRAP
   1  a blank isn't a zero          GAP
   1  vacant flats skipped          VACANT
   1  decimal commas read           LOW
```

The harness runs the slice the way Shamsa will, on Arjun's export, and checks three
things: it runs end to end, it answers her question correctly, and it builds nothing else.
The starter fails all three ways. It writes a dashboard, a forecast, an SAP batch file and
a run log nobody asked for. And its visit list would send crews to accuse customers:

```
WRAP  rollover isn't tamper  FAIL  old registers wrap at 99,999. That's not tampering:
      RK-4123 flagged tamper, RK-4129 flagged tamper
GAP   a blank isn't a zero   FAIL  a blank is a missed reading, not zero use and not a
      drop: RK-4102 flagged tamper, RK-4103 flagged tamper, RK-4116 flagged tamper
```

It reads a blank as zero, so a missed reading looks like the register fell to nothing.
That's "tamper" on five meters that are fine, and the three that really stopped
reporting are listed as tampering too.

**The order to fix them in isn't the order of the counts.** A crew knocking on a door to
accuse someone of tampering, wrongly, is worse than any dashboard. Fix what the list says
before how it looks. But fix the scope first anyway: it's the cheapest and it makes
everything else smaller to read.

## 3. The build

Three changes, each from the call. The scores are real runs.

**Fix 1: one question, one file. 5/14 to 9/14.**

The pipeline classes, the plugin registry and the four publishers go. `dashboard.py`,
`forecast.py` and `billing_sync.py` go with them: delete them. What's left is a 70-line
script that reads two files and writes `visits.csv`, sorted by zone then meter, because
that's how Shamsa sends crews out. Same detection rules as before, still wrong.

**Fix 2: read the data the way Arjun writes it. 9/14 to 11/14.**

```python
raw = r["register_kwh"].strip()
if raw:
    out[meter][day] = float(raw.replace(",", "."))  # decimal commas
```

A blank is no reading, so it's left out, not stored as zero. Decimal commas are decimals:
dropping them made light users look stuck for a week. The blanks stop looking like
tampering.

**Fix 3: Shamsa's rules. 11/14 to 14/14.**

In order, one reason per meter: a drop that isn't a rollover near 99,999 is tampering; no
reading for three days is not reporting; vacant and disconnected flats are skipped; seven
flat days on an occupied account is stuck. "Today" is the last date in the export, so the
same file gives the same list every time.

**Then next week.**

```bash
python3 recipes.py 28 eval --nextweek
```

A new week's export: smaller tampering drops, three rollovers, more disconnected flats, and
two dead meters whose rows are missing instead of blank. A version that passes 14/14 today
by checking "the last three rows are blank" scores 13/14 on `--nextweek`: it never sees
the meters that sent no rows at all. Arjun told you: "sometimes the whole row is missing".

The whole thing: [`solution/run.py`](solution/run.py).

## 4. The handover

A proof of value nobody runs after you leave proved nothing:

- **Owner:** Shamsa, by name. She runs it at six from Arjun's 5am export and sends crews
  from it. Not Abdulla's team.
- **First week:** run it with her every morning. Count how many visits found a real fault.
  That count is the board slide.
- **How she'll know it's wrong:** a crew finds nothing wrong at a flagged meter. She tells
  you which meter and why; that's next week's test case in `mine.json`.
- **Switch it off:** stop running the script. Nothing else depends on it, on purpose.
- **Tell Abdulla:** forecasting and billing are written down as "after the board", with
  what each would need. One working thing beats four slides.

## Write your own

The checks test what we thought of. Write one-meter cases for what they don't: a rollover
on a meter that's also vacant, a tampering drop of 5 kWh, a stuck meter with one missing
day in the middle. Add them to `exercise/slice/mine.json`; the format is at the top of
`exercise/checks/checks.py`, and there are three examples in `solution/mine.json`. See also
[writing evals](../../guides/writing-evals.md).

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 28"**: Claude plays Abdulla, Shamsa and Arjun. You
  type anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 28"**: Claude runs the evals, reads your code and reviews it like a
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
