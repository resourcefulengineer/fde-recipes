# Review notes: recipe 05

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/forecast.py`: how no-show rates are learned and shifts flagged
- `exercise/evals/mine.json`: their own histories

## Run

- `python3 recipes.py 05 eval`
- `python3 recipes.py 05 eval --june`

Also read `exercise/evals/checks.py` and `exercise/evals/fixtures.json` for what's tested.

## Worst first

1. Missing the empty shifts: Falcon agency shifts or unreliable staff on Thursday and
   Friday nights not flagged. That's the whole point
2. Flags nobody reads: weekday and lunch flags, or so many false flags Joy gives up
3. Blaming the wrong person: swaps not applied, so reliable staff who find cover look like no-shows
4. Sick-with-notice and late counted as no-shows
5. Ramadan weeks in the history

If the learner built anything that reads reviews, it's out of scope and should be called
out even if every check passes.

## Look for

- Agency staff keyed by agency, not by the per-shift ID.
- Swaps applied before counting, using the swaps sheet, not guessed from attendance.
- "No-show" defined as one status, with who said so.
- Ramadan as a date range from the call, not a guess from shift times.
- Some minimum history before trusting a rate. One missed shift isn't a pattern.
- A threshold with a comment, and flags only on the nights Joy can't cope with.

## The handover

Done well, it names Joy as owner with a Sunday 18:00 deadline, measures uncovered weekend
no-shows rather than stars, raises Falcon's record as a contract issue, and keeps the
sentiment dashboard out of scope with a reason.
