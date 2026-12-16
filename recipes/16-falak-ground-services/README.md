<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 16. Falak Ground Services wants shift handovers written for them

*"On the stand, on time. Falak."*

Falak Ground Services handles ninety turns a day at Muscat airport, across three shifts.
At every shift change a duty manager writes a handover for the next one, and the VP of
operations says they're bad. He wants the ops team's summariser to write them instead. It writes fluent handovers. They're wrong in
ways that matter more as the week goes on.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 16 call     # interview the customer
python3 recipes.py 16 eval     # see the handovers fail, then fix them
```

Then come back. Everything below gives the answers away.

## The people

- **Graham, VP operations.** Has an audit finding and a regulator follow-up in April. Saw
  the summariser in a demo.
- **Deepa, senior duty manager.** Has read a thousand handovers at the 0545 briefing.
  Signs off safety items by name.
- **The summariser.** The ops team's model. You can't change it. You can change what you
  give it.

## 1. The call

Graham opens with the ask. The facts are with Deepa.

| Ask | Who | What you learn |
|---|---|---|
| "What happens if you do nothing?" | Graham | An audit finding: a fuel spill missed by two handovers in a row |
| "How do people write that something's fixed?" | Deepa | By the kit's name, not the ticket number. The names are in equipment.json |
| "What counts as a safety item?" | Deepa | Fuel, FOD, injuries, near misses, smoke, fire, whatever the tag says |
| "Who can close a safety item?" | Deepa | A duty manager, by name. "Cleared" doesn't close it |
| "How do you know when something was first reported?" | Deepa | You don't. Everything says "this shift" |
| "How long should notes stay?" | Deepa | One shift, unless someone writes them again |
| "How do you read the handover?" | Deepa | One screen at the 0545 briefing. Ten lines |
| "Does kit ever break again after it's fixed?" | Deepa | All the time. It should come back with its first date |
| "Who runs this once we've gone?" | Graham | "The duty managers, all five." They rotate |

> **Ask this out loud:** "Take the fuel spill on stand 7. Walk me through every log line
> about it, shift by shift, until someone could say it was closed."

Then Graham cuts in twice. First: can it predict which equipment breaks next? Then: send
the handover to every ramp agent on WhatsApp. Both are traps. The audit finding is about
one thing, a safety item lost between shifts, and neither helps. Broadcasting a handover
that drops safety items just spreads the problem. "After April, and here's why."

**What you now know:** a handover isn't a summary. It's state: what's open, since when,
and whether it's safety. The model is good at sentences and bad at state, so state can't
live in its output.

## 2. First access

```bash
python3 recipes.py 16 eval
```

```
Score: 6/19

Failures, grouped
   5  safety_kept               S01, S02, S03, S04, S05
   3  stays_closed              R01, R02, R03
   2  right_shift               T01, T02
   2  forgets_notes             N01, N03
   1  fits_one_screen           L01
```

The eval runs Monday to Wednesday, five shifts of logs, through your handover in order,
and checks what each handover says. The starter does what the ops team does today:

```python
text = state.get("last", "") + "\n" + "\n".join(shift["lines"])
lines = summarise(text)
```

Last handover plus this shift's log, into the model. So the model re-reads its own output
every shift. "BL4 back in service" doesn't name GSE-114, so the belt loader stays broken in
the handover forever (R01). "Minor FOD on taxi lane C" is dropped on the first shift,
because the model decided "minor" wasn't worth a duty manager's time (S01).

**The order to fix them in isn't the order of the counts.** Safety is first, and not
because it has the most failures: S03 and S04 are the audit finding exactly. "SR-31 spill
cleared by ramp team" sounds closed, so the model drops it, and nobody has signed it off.
By the time Deepa does sign it off, it's been missing for two handovers.

## 3. The build

Four changes, each from the call. The scores are real runs.

**Fix 1: keep the state yourself. 6/19 to 11/19.** [`solution/handover.py`](solution/handover.py)

```python
items[item] = {"text": desc, "since": shift["name"], "safety": safety}
```

Open items in a dict, with the shift they were raised. Last shift's prose is never read
again. Notes are kept for the shift they're in and no longer. The model gets this shift's
notes only, and phrases them. That fixes "this shift", stale notes and the length in one
go.

**Fix 2: what people call the kit. 11/19 to 14/19.**

```python
for item, names in equipment.items():
    if any(re.search(rf"\b{re.escape(n.lower())}\b", low) for n in names):
        return item
```

"BL4", "tug 6", "jet bridge stand 12". Read the names from equipment.json, not from this
week's log, so a new tug works next week.

**Fix 3: safety by Deepa's words, not the tag. 14/19 to 17/19.** Fuel, FOD, injury, near
miss, smoke, fire, whatever the tag says. Once an item is safety, it stays safety.

**Fix 4: a name closes it. 17/19 to 19/19.**

```python
if not items[item]["safety"] or SIGNED_OFF.search(text):
    del items[item]
```

"Cleared", "cleaned up", "first aid given": none of them close a safety item. "Signed off
by Deepa" does.

**Then next week.**

```bash
python3 recipes.py 16 eval --nextweek
```

New kit, an injury logged as "minor", a fuel smell "cleared by fire service" with no name
on it, a catering truck with smoke that someone calls serviceable, and a GPU that's fixed
on Sunday night and trips again on Monday. That last one has to come back with "since Sun
day", not as new. Without the sign-off rule, a version passes 17/19 above and 9/11 here.
Ours passes 11/11.

## 4. The handover

Five duty managers rotate, and Graham's answer was "all of them". Rules need one owner
even when the shifts don't.

- **Owner:** Deepa owns the rules: the safety words, and the kit list in equipment.json.
  A new tug goes in the list the day it arrives.
- **How you know it's broken:** a safety item that was open and isn't, with no sign-off in
  the log. Check that every shift, automatically; it's one comparison of two states.
- **What to do:** the duty manager writes the handover by hand, as today. The state file
  is still right; only the writing stopped.
- **Tell Graham, for April:** the number is safety items open at each handover, and none
  lost between shifts. Show the regulator the week, not the tool.
- **Tell the ops team:** the summariser is fine for notes. It must never decide what's
  open.

## Write your own

The cases test what we thought of. Some things in the week they don't check: the near miss
SR-34 marked SAFETY while it's open, OPS-56 still saying "since Mon day" on Wednesday,
the water truck raised on Wednesday. Add cases to `exercise/evals/mine.json`; the format is at the top of `exercise/evals/checks.py`, and
[writing evals](../../guides/writing-evals.md) has the habit.

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 16"**: Claude plays Graham and Deepa. You type
  anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 16"**: Claude runs the evals, reads your code and reviews it like a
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
