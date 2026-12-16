# Review notes: recipe 11

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/reminders/pipeline.py`: who gets what, on which channel, saying what
- `exercise/evals/mine.json`: their own cases

## Run

- `python3 recipes.py 11 eval`
- `python3 recipes.py 11 eval --nextweek`

Also read `exercise/evals/checks.py` for what counts as giving a department away, and the
data in `exercise/customer/` (patients, consents, recycled numbers).

## Worst first

1. A message that names a sensitive department or its doctor
2. A message to a number that now belongs to someone else
3. A message with no current consent for that channel (never given, or withdrawn)
4. A child's reminder going to the child instead of the guardian
5. Wrong language

## Look for

- Department and doctor left out of every template, not just sensitive ones. A list of
  "sensitive departments" in the pipeline is a smell.
- Latest consent per channel, by date. Not "any granted record".
- The recycled check run against the number actually being messaged (the guardian's, for a
  child), and only when the number changed hands after it was last verified.
- Held messages that should be followed up going to the front desk list, with a reason.
- Age worked out on the appointment date.
- Nothing hardcoded for specific patients or appointments. `--nextweek` catches most of it.

## The handover

Done well, it names Zubair's front desk as owner of everything the pipeline doesn't send,
makes Sophie's sign-off on wording a written rule, says who checks the monthly recycled list
arrived, and has one switch that sends everything to the front desk instead.
