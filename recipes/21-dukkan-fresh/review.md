# Review notes: recipe 21

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/tool/feedback.py`: the question the tablet asks when someone gives up
- `exercise/analysis/dropoff.py`: the analysis of where staff drop off
- `exercise/evals/mine.json`: their own checks on the analysis

## Run

- `python3 recipes.py 21 eval`
- `python3 recipes.py 21 eval --december`

Also read `exercise/tool/screens.md`, `exercise/customer/data/stores.csv` and the first
lines of `exercise/customer/data/events.csv`.

## Worst first

1. Recording who answered. Staff stop using the tool, and the login is the manager's, so
   the name is wrong anyway
2. Numbers that include the training store or duplicates. Every decision made on them is
   off, and Badr will repeat them in a meeting
3. Shifts worked out in UTC. The night shift's problem gets blamed on the evening shift
4. A feedback question nobody can answer: English only, free text, no way to skip
5. Everything else

If the files are still the untouched starter, say so in one line, name the worst problem
(the feedback row logs the manager's login as the user), and stop there. Don't invent praise.

## Look for

- Filters before counting, each one tied to something Swathi said: store 99 out, event ids
  deduplicated, timestamps moved to Muscat time.
- The analysis computing the worst screen and store from the data, not hard-coding
  "login" or 104. `--december` catches that: the biggest drop moves to the scan screen.
- Feedback as buttons in the store's own tablet language, with skip, and nothing in the
  row that identifies a person.
- The conclusion they'd take to Badr. The data says the PIN screen at night, not lazy
  staff. Do they say that, and propose removing the PIN for reporting rather than a
  leaderboard?

## The handover

Done well: Swathi owns the monthly analysis with the three filters written down; the
feedback reasons go into her report next to completion; and Badr hears "the night shift
can't log in" with numbers, before he announces a bonus rule.
