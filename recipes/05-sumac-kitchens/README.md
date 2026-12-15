<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 05. Sumac Kitchens wants sentiment analysis on its reviews

*"Fresh off the grill since 2009."*

Sumac Kitchens runs six grill restaurants in Doha. Their reviews slid from 4.5 to 4.1 this
year, and the managing director wants sentiment analysis on every review, with a dashboard
an agency already demoed.

That's the ask. What you end up building is smaller and aimed somewhere else, and the call
is how you find out where. There's a starter in the repo already. It fails 13 of 19 checks.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 05 call     # interview the customer
python3 recipes.py 05 eval     # see the flags fail, then fix them
```

Then come back. Everything below gives the answers away.

## The people

- **Richard, managing director.** Reads every review. Liked the agency's dashboard. Wants the
  stars back.
- **Joy, operations manager.** Builds every rota, every Sunday. Finds out who didn't come at
  six o'clock on a Friday, when it's too late.
- **Ramesh, head chef at the Corniche branch.** Twelve in the kitchen. Knows what happens on
  the staff WhatsApp group.

## 1. The call

Richard opens with the ask. The facts are with Joy and Ramesh, but the first clue is Richard's.

| Ask | Who | What you learn |
|---|---|---|
| "What do the bad reviews actually say?" | Richard | Slow service, cold food, nobody at the door. Thursday and Friday nights |
| "What happens if you do nothing?" | Richard | The real goal: Friday night is forty percent of the week, and the place across the road is taking it |
| "Why is service slow on busy nights?" | Joy | People don't turn up. She finds out when the doors open |
| "Which shifts are hard to cover?" | Joy | Thursday and Friday nights. Weekdays and lunches they cope |
| "Do you use agency staff?" | Joy | Every weekend night. Falcon sends a different person each time and four in ten don't come |
| "What counts as a no-show?" | Joy | Didn't come, didn't call. Sick before noon is notice. Late is late |
| "Is any time of year different?" | Joy | Ramadan, 18 Feb to 19 Mar: iftar to 2am, half the team fasting. Don't learn from it |
| "Do staff swap shifts?" | Ramesh | All the time, on WhatsApp. Joy types swaps in days later; the rota still shows the original name |
| "When do you build the rota, and when would you need this by?" | Joy | Sunday afternoon. Anything after six on Sunday is too late |

> **Ask this out loud:** "What do the bad reviews actually say?" When someone asks for a
> tool to understand something, check whether they already understand it. Richard reads every
> review. He knows.

Then Richard interrupts twice. First: can we still do the sentiment dashboard, the board
liked the demo? Then: reply to every Google review automatically. Both are traps, and the
first one is the original ask coming back. A dashboard that says "slow on Fridays" every
day doesn't put a single extra person on the floor. Auto-replies apologise for the problem
without fixing it. The right answer is "not now, and here's why", with the why being Joy's
Friday nights.

**What you now know:** the project is "tell Joy on Sunday which Thursday and Friday night
shifts are likely to go empty, so she can line up cover". Smaller, cheaper, and aimed at
the cause.

## 2. First access

```bash
python3 recipes.py 05 eval
```

```
Score: 6/19

Failures, grouped
   3  swapped_shifts            X01, X02, W05
   2  not_a_no_show             X03, X04
   2  ramadan_weeks             X05, W07
   2  agency_staff              X07, W04
   2  weekend_nights_only       X09, W03
   1  catches_empty_shifts      W01
   1  flags_worth_a_call        W02
```

The `X` checks are small made-up histories, one per thing Joy or Ramesh said. The `W`
checks are the two weeks after the history ends, 26 April to 9 May, with what really
happened. On those, the starter caught 1 of 10 empty weekend-night shifts and raised 31
flags, 2 of them real. Joy would stop reading after the first Sunday.

Here's one reason. A shift in the rota, and its attendance record:

```
rota_history.csv        H00222,2026-01-15,Thu,17:00,00:00,Corniche,runner,S113
attendance_history.csv  H00222,S107,present
```

The rota says S113. S107 clocked in. The swaps sheet says S113 swapped it to S107 on the
WhatsApp group. Read the rota alone and S113 is a no-show. S113 swaps a lot, and always
finds cover.

**Count is not severity.** Swaps are the biggest group. But until the flags are on the
right nights, nothing else matters: 26 of the starter's 31 flags in the held-out weeks were
on weekdays or lunches. Fix where you look first.

## 3. The build

Five changes, each from the call. The scores are real runs.

**Fix 1: only Thursday and Friday nights. 6/19 to 7/19.**

```python
def _risky(r):
    return r["day"] in ("Thu", "Fri") and r["start"] >= "17:00"
```

Learn only from those shifts, and flag only those. One point, because it exposes the next
problem: once you only look at weekend nights, people who call in sick on Fridays look
unreliable. That's check X03's group going from two failures to three.

**Fix 2: agency staff by agency. 7/19 to 10/19.** Falcon sends a different person every
time, so every Falcon ID has one shift of history and a rate of 0 or 1. The agency is the
one with a record. Key them as `agency:FALCON`, and Falcon shifts get flagged before
anyone's met the person.

**Fix 3: only a no-show is a no-show. 10/19 to 14/19.** Sick before noon is notice: Joy
can cover it. Late is late: they came. The held-out flags are now worth reading.

**Fix 4: apply the swaps. 14/19 to 18/19.** The swaps sheet says who was really meant to
be there. Charge the shift to them, not to the name on the plan.

**Fix 5: leave out Ramadan. 18/19 to 19/19.** Different hours, half the team fasting. A
cook who missed three iftar shifts isn't a Friday-night risk in May.

**Then a different month.**

```bash
python3 recipes.py 05 eval --june    # two weeks in June, same history
```

Same history, different weeks, different staff on the rota. If you tuned the threshold
until May passed, this is where it shows. The starter scores 1/7. Ours passes with a
threshold anywhere from 0.1 to 0.3, which is the point: the facts do the work, not the
number.

The whole thing: [`solution/forecast.py`](solution/forecast.py).

## 4. The handover

The forecast is a list Joy reads on Sunday. Make that list the product:

- **Owner:** Joy. She runs it on Sunday afternoon and gets a list before six.
- **The number that proves it:** Thursday and Friday night no-shows that weren't covered.
  Count them for four weeks before go-live, then four weeks after. The stars come later.
- **Tell Richard:** the review score is a lagging number. If uncovered no-shows drop and the
  stars don't move in two months, then look at the reviews again.
- **Tell Joy's agency contact:** Falcon misses about four shifts in ten. That's a contract
  conversation, not a forecasting one.
- **Swaps:** the forecast is only as good as the swaps sheet. A swap typed in on Tuesday is
  fine. One never typed in is a no-show that wasn't.
- **Not in scope, on purpose:** the sentiment dashboard and automatic review replies.

## Write your own

The 19 checks test what we thought of. Add your own histories to
`exercise/evals/mine.json`, in the same shape as `exercise/evals/fixtures.json`. Good ones
to write: iftar shifts that start at 17:30, a Falcon worker on a Friday lunch, someone who
covered a swapped shift and was late. See [writing evals](../../guides/writing-evals.md).

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 05"**: Claude plays Richard, Joy and Ramesh. You type
  anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 05"**: Claude runs the evals, reads your code and reviews it like a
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
