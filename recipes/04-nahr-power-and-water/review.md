# Review notes: recipe 04

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/baseline.py`: the baseline calculation
- `exercise/evals/mine.json`: their own cases

## Run

- `python3 recipes.py 04 eval`
- `python3 recipes.py 04 eval --november`

Also read `exercise/evals/checks.py` and `exercise/evals/fixtures.json` for what's tested,
and the first lines of `exercise/customer/calls_october.csv` for the export's shape.

## Worst first

1. Counting rows as calls: every transfer becomes two short calls, and the baseline looks
   better than reality
2. Leaving hold or wrap-up out of handling time: the AI gets credit, or blame, for time it never touched
3. No repeat rate, or a repeat rate that counts transfers as repeats
4. Duplicate days counted twice
5. Screens left open dragging the average, or dropped without saying how many

## Look for

- Legs grouped by call_id before anything is summed, and not relying on the file's order.
- Duplicates removed by (call_id, leg), not by dropping "similar" rows.
- A named constant for the two-hour cut-off, with who said so.
- Repeats defined per handled call, with a seven-day window, and abandoned calls left out.
- Handling time and repeat rate reported together.
- Code Lakshmi can rerun next month on a new file without editing it.

## The handover

Done well, it names Lakshmi as owner, reports handling time and repeat rate side by side,
tells Abdulrahman the thirty percent target was set against a number nobody measured, and
asks IT to fix the export that runs twice.
