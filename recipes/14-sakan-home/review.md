# Review notes: recipe 14

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/pipeline/pipeline.py`: translate_batch and plan_review
- `exercise/evals/mine.json`: their own pages with checks

## Run

- `python3 recipes.py 14 eval`
- `python3 recipes.py 14 eval --nextbatch`

The untouched starter scores 6/21, and 4/18 on --nextbatch.

Also read `exercise/customer/mt.py` for what the engine does and its one switch ({{ }}
tags), and `exercise/evals/checks.py` for what each check means.

## Worst first

1. A size or range changed: a customer orders the wrong size and Sakan pays the return
2. English published on the Arabic site with no warning
3. A brand translated, ours or a supplier's
4. Codes and sizes not isolated, so they scramble on phones
5. A review plan that doesn't fit two people, or skips the best sellers

## Look for

- Protection before translation ({{n}} tags), not repair after. Fixing reversed numbers
  afterwards is guessing.
- Brands read from glossary.csv, not typed into the code. --nextbatch has new ones and
  one in capitals. "oasis" in lower case is a word, not the brand.
- A check on every page after translation, and a hold with a reason when it fails.
  Holding everything isn't a fix: plain pages must publish.
- U+2066 / U+2069 around codes and sizes, not U+200E marks sprinkled in.
- A review plan that is held pages first, then best sellers, then a spot check per
  category, and fits the budget. Seeded, so the same batch gives the same plan.

## The handover

Done well, it names who owns the glossary (Hana, and how a new supplier brand gets added
before its pages run), what the daily report shows (held pages and why, the plan for Hana
and Yousef), and what to tell Callum: not "forty thousand live on launch day" but the top
sellers correct on launch day and the rest as they pass, with the held rate as the number
to watch.
