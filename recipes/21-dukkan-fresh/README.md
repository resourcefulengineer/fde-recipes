<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 21. Dukkan Fresh wants staff made to use the shelf-gap tool

*"Fresh on the shelf by seven."*

Dukkan Fresh runs twelve grocery stores across Oman. Last year it bought a tablet
tool so staff report empty shelves overnight and the warehouse restocks first thing. Half
the stores barely use it. Badr, the director of store operations, wants you to make them:
a rule, a bonus, a leaderboard. Nobody has asked the people holding the tablet.

You build two things: a way for the tool to ask staff why they gave up, and an analysis of
a month of usage logs that shows where they give up.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 21 call     # interview the customer
python3 recipes.py 21 eval     # see the tool and the analysis fail, then fix them
```

Then come back. Everything below gives the answers away.

## The people

- **Badr, director of store operations.** Paid for the tool. Thinks the fix is
  discipline. "They're paid to use it."
- **Swathi, BI analyst.** Exports the usage logs every month. Knows what's messy in them.
  Nobody has asked her why the numbers are low.
- **Biju, night supervisor at the Seeb store.** Runs eight people on nights, when the
  restocking happens. "Nobody's asked us anything. You're the first."

## 1. The call

Badr opens with "make them". The facts are with Biju and Swathi, and Badr only
mentions Biju if you ask who actually uses the tool.

| Ask | Who | What you learn |
|---|---|---|
| "What happens if the shelves stay empty overnight?" | Badr | The real goal: about thirty empty spots per store at the morning audit |
| "Walk me through reporting one empty shelf." | Biju | Six screens, with a trolley in the other hand |
| "Whose login is on the tablet at night?" | Biju | The manager's. It locks after a minute. Nobody on nights has the PIN |
| "What languages does your night crew read?" | Biju | Malayalam, Hindi. The tablet has a language setting. The app ignores it |
| "What would worry your staff about feedback being recorded?" | Biju | Names. They'll think it's for ranking, and stop |
| "If the tablet asked why you stopped, how should it ask?" | Biju | Buttons, not typing. Gloves on. And let me skip |
| "What do you do instead?" | Biju | Write gaps on paper for the morning shift |
| "Are there stores in the data that aren't real?" | Swathi | Store 99, HQ's training tablet. Always finishes |
| "What time zone are the timestamps in?" | Swathi | UTC. Stores are on Muscat time, four hours ahead |
| "Are there duplicate events?" | Swathi | Slow wifi resends. Same event id, twice or more |

> **Ask this out loud:** "Can I talk to someone who used it last night?"

That's the whole recipe. Badr's version of the problem is attitude. Biju's is a PIN he
doesn't have. You only hear Biju's if you ask for him.

Then Badr twice: a leaderboard with staff names, and predicting empty shelves from sales
data. Both are traps. The tablet is logged in as the manager, so a leaderboard ranks
managers, and the staff already fear exactly that. Prediction is a separate project, and
it doesn't fix a tool nobody can log into at night.

**What you now know:** nobody is refusing to use the tool. The night shift, when most gaps
are found, mostly can't get past the PIN screen.

## 2. First access

```bash
python3 recipes.py 21 eval
```

```
Score: 4/17

Failures, grouped
   3  store_language                F02, F03, F04
   3  real_sessions                 A02, A03, A04
   2  shifts                        A07, A08
   1  one_tap                       F01
   1  no_names                      F05
   1  local_time                    F07
   1  funnel                        A05
   1  taps                          A09
```

The F checks are the feedback prompt. The starter asks "Please describe the problem you
had on this screen" in a text box, in English, and logs the user, which is always the
manager. The A checks are the analysis. The starter counts what's in the file, and the
file lies three ways. Here is what it tells Badr, next to the truth:

| | Starter | Truth |
|---|---|---|
| Sessions | 1432 | 1372 |
| Completion | 49.1% | 46.9% |
| Morning / evening / night | 70% / 37% / 45% | 68% / 66% / 23% |
| Screens per report | 6.6 | 6.2 |

The starter says the evening shift is the problem. It's the night shift, by a mile. Night
sessions start between 22:00 and 06:00 in Muscat, which is 18:00 to 02:00 UTC, and a UTC
clock files half of them under "evening".

**The order to fix them in isn't the order of the counts.** Logging names first: the day
staff see their names in a log, the tool loses its last users. Then the shift mix-up,
because it points Badr at the wrong people. The language checks count three but are one
fix.

## 3. The build

Four changes, each from the call. The scores are real runs.

**Fix 1: ask the way Biju said. 4/17 to 10/17.**
[`solution/feedback.py`](solution/feedback.py)

```python
OPTIONS = ("opt_no_pin", "opt_scan_fails", "opt_too_slow", "opt_no_time", "opt_skip")

def record(store_id, screen, choice, session, now_utc):
    return {"store_id": store_id, "screen": screen, "reason": OPTIONS[choice],
            "local_time": now_utc.astimezone(MUSCAT).isoformat(timespec="seconds")}
```

Five buttons, one of them Skip, in the store's tablet language from `stores.csv`. The
strings were already translated in `strings.json`; nothing used them. No user, no staff
id: the login is the manager's, so it would be wrong, and Biju said it would be read as
ranking. Local time, so a reason logged at 00:15 lands in the night shift.

**Fix 2: drop the training store. 10/17 to 14/17.** Store 99 is HQ's training tablet. 60
sessions, every one finished. It pads every total.

**Fix 3: one event, once. 14/17 to 15/17.** Slow wifi resends events with the same id.
Without dedupe, a report looks like 6.6 screens instead of 6.2.

**Fix 4: Muscat time. 15/17 to 17/17.** Add four hours before working out the shift. Night
completion drops to 23%, and 559 of the 729 unfinished sessions end on the PIN screen.

**Then this month.**

```bash
python3 recipes.py 21 eval --december   # 1 to 17 December, same tool, new problems
```

December's logs have the same three traps and a different story: some stores started
leaving the PIN with the night crew, and four stores with fogged chiller cameras now lose
most sessions at the scan screen. The worst store moves from Seeb to Al Khuwair. If you
hard-coded "login" or 104, this is where it shows.

The whole thing: [`solution/feedback.py`](solution/feedback.py) and
[`solution/dropoff.py`](solution/dropoff.py).

## 4. The handover

The analysis is for Badr, so the handover is a sentence he'll repeat: "Night shift
completes 23% of reports. Most stop at the PIN. Nobody on nights has it."

- **Owner:** Swathi, monthly, with the three filters written next to the numbers: no store
  99, deduplicate event ids, Muscat time.
- **The feedback reasons** go into her report next to completion per store. In a month,
  Badr reads why, in staff's own buttons.
- **What to fix next:** reporting a gap without the manager's PIN. That's the vendor's
  change, and it's worth more than any bonus rule.
- **What not to build:** the leaderboard. Write down why, so it doesn't come back.

## Write your own

The checks test what we thought of. Add your own in `exercise/evals/mine.json`. Each is
one assertion on what `analyse()` returns:

```json
{"id": "M01", "key": "completion_by_shift.night", "op": "<", "value": 0.4,
 "why": "Biju said the night shift can't log in."}
```

`key` is a dotted path into the result, `op` is one of `==`, `!=`, `<`, `>`, `in`. Good
ones to write: night is the worst shift by far, most unfinished sessions end at login,
Biju's store is the worst. Add your own keys to `analyse()` if you need them.

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 21"**: Claude plays Badr, Swathi and Biju. You
  type anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 21"**: Claude runs the evals, reads your code and reviews it like a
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
