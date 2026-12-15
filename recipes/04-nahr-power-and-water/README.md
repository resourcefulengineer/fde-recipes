<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 04. Nahr Power & Water wants AI to cut call handling time

*"Power and water, every day."*

Nahr Power & Water runs the customer call centre for a utility: sixty agents, three
shifts. The director of customer service wants AI to cut handling time by thirty percent
before summer, and the board has seen the vendor's demo. Thirty percent of what?

So the first thing you build isn't AI. It's the baseline: today's numbers, from the call
log. The quick version gets 17 of 24 checks wrong.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 04 call     # interview the customer
python3 recipes.py 04 eval     # see the baseline fail, then fix it
```

Then come back. Everything below gives the answers away.

## The people

- **Abdulrahman, director of customer service.** Promised the board thirty percent. Thinks
  handling time is "about four minutes".
- **Lakshmi, workforce planning analyst.** Writes the monthly report. Knows everything wrong
  with the export, and has a workaround for each.
- **Asif, team leader on the floor.** Runs the evening shift. Knows what agents do after the
  customer hangs up.

## 1. The call

Abdulrahman opens with the ask. The facts are with Lakshmi and Asif.

| Ask | Who | What you learn |
|---|---|---|
| "What happens if you do nothing?" | Abdulrahman | The real goal: summer doubles the calls, HR wants twenty more agents, the board said try AI first |
| "What is your handling time today, and where does that number come from?" | Abdulrahman | "About four minutes." From the vendor's pitch deck. Never measured |
| "How does a transferred call show up in the log?" | Lakshmi | One row per leg, same call_id. It belongs to the queue it came in on |
| "Is the export reliable? Any duplicates?" | Lakshmi | The export runs twice some days. Every row on those days is in the file twice |
| "What about calls where the customer hung up before anyone answered?" | Lakshmi | In the log with no agent and zero talk. Not handled calls |
| "Are there calls that are suspiciously long?" | Lakshmi | Over two hours is a screen left open. Leave it out of the average, and count it |
| "What counts as handling time for one of your agents?" | Asif | Talk, hold and wrap-up. `talk_sec` has none of the other two |
| "What happens when an agent rushes a call?" | Asif | They ring back. Same account within a week is a repeat |
| "Who will run this report every month once we've gone?" | Lakshmi | Lakshmi, on the first of every month |

> **Ask this out loud:** "Where does the four minutes come from?" Any number someone
> quotes before you've looked at their data, ask where it came from. This one came from the
> vendor selling the AI.

Then Abdulrahman interrupts twice. First: score every call for empathy, because HR keeps
asking. Then: a live wallboard of handling time per agent. Both are traps. The first is a
new model with no baseline of its own. The second makes agents rush, which is exactly how
handling time "drops" while repeat calls go up. The right answer is "not now, and here's
why".

**What you now know:** nobody can say AI cut handling time by thirty percent until someone
can say what handling time is. The deliverable for week one is a number Lakshmi can rerun
every month, that counts a call the way the floor does, and that reports repeat calls next
to handling time so nobody can win one by losing the other.

## 2. First access

```bash
python3 recipes.py 04 eval
```

```
Score: 7/24

Failures, grouped
   4  repeat_calls              F15, F16, F17, O05
   3  transfers                 F05, F06, F07
   3  screens_left_open         F13, F14, O04
   2  hold_and_wrap_up          F08, F09
   2  duplicate_rows            F10, O03
   2  month_handling_time       O02, O06
   1  month_calls               O01
```

The starter does what a quick script does: one row is one call, handling time is
`talk_sec`. On October it says 670 calls and 242 seconds. About four minutes. That's the
vendor's number, and now you know where it came from. Here is one call from the log:

```
call_id,leg,account,queue,agent,start,talk_sec,hold_sec,acw_sec
C1000051,1,75452866,outage,A125,2026-10-01 11:26:54,224,0,116
C1000051,2,75452866,meters,A121,2026-10-01 11:30:38,187,0,40
```

One customer, one call, transferred once. The quick version counts it as two calls of about 205
seconds each. The agents spent 567 seconds on it.

**Count is not severity.** Repeat calls are the biggest group, but nothing else is right
until a call is a call. Fix the transfers first.

## 3. The build

Five changes, each from the call. The scores are real runs.

**Fix 1: a call is a call_id, not a row. 7/24 to 14/24.** Group the legs by `call_id` and
add them up. The call belongs to the queue of its first leg, because that's how Lakshmi has
always reported it, and her report is what the board compares against.

**Fix 2: handling time is talk, hold and wrap-up. 14/24 to 16/24.**

```python
total = sum(int(p["talk_sec"]) + int(p["hold_sec"]) + int(p["acw_sec"]) for p in parts)
```

Asif's agents spend a minute or two typing notes after every call. Leave that out and an
AI that writes the notes for them saves nothing, on paper.

**Fix 3: screens left open. 16/24 to 19/24.** Anything over two hours is someone who went
home with the call still open. Leave it out of the average and report how many, so the
number is honest about what it dropped.

**Fix 4: the duplicate days. 19/24 to 21/24.** The export runs twice on some days. Key
each row by `(call_id, leg)` and keep one. Before this fix the month's call count was
already right, because grouping by call_id hid the duplicates, but every leg on the 14th
and 27th was counted twice in the handling time.

**Fix 5: repeat calls. 21/24 to 24/24.** For each handled call, did the same account call
again within seven days? A transfer is not a repeat, and a call ten days later isn't one
either. This is the number that stops anyone "cutting" handling time by rushing.

The real October baseline: 532 handled calls, 417.3 seconds, 42 abandoned, 4 left out,
14.1% repeat rate. About seven minutes, not four.

**Then a month you haven't seen.**

```bash
python3 recipes.py 04 eval --november    # the storm month, rows shuffled
```

November's export comes out in no particular order, has transfers with three and four
legs, and duplicates on different days. If your code assumed rows were sorted, or that leg
1 always comes before leg 2 in the file, this is where it shows. The starter scores 0/7.

The whole thing: [`solution/baseline.py`](solution/baseline.py).

## 4. The handover

The baseline is the deliverable. The AI project comes after it:

- **Owner:** Lakshmi. She runs it on the first of every month, the same script, so October
  and next June are measured the same way.
- **The numbers that prove it:** handling time and repeat rate, side by side, every month.
  417 seconds and 14.1% in October. If handling time drops and repeats rise, nothing was saved.
- **Tell Abdulrahman:** the thirty percent target was set against four minutes. Against the
  real seven, ask the board what they actually need: fewer agents hired for summer. That's
  the number to report.
- **Tell IT:** the export job runs twice on some days. Fixing it at the source is cheaper
  than every report working around it.
- **Not in scope, on purpose:** empathy scoring and per-agent wallboards.

## Write your own

The 24 cases test what we thought of. Add your own to `exercise/evals/mine.json`: a few
rows written out by hand and the numbers you expect. Good ones to write: three calls from
one account in five days, a call that's exactly two hours, a transfer where the customer
hung up before the second agent answered. See [writing evals](../../guides/writing-evals.md).

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 04"**: Claude plays Abdulrahman, Lakshmi and Asif.
  You type anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 04"**: Claude runs the evals, reads your code and reviews it like a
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
