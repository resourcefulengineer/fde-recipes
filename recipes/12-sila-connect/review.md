# Review notes: recipe 12

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/analysis/top_issues.py`: labels each ticket, counts the top issues
- `exercise/evals/mine.json`: their own checks

## Run

- `python3 recipes.py 12 eval`
- `python3 recipes.py 12 eval --nextmonth`

Also read `exercise/evals/scoring.py` for what each check means, and skim
`exercise/customer/tickets.csv` and `category_map.csv`.

## Worst first

1. A top-five list that's wrong for the last twelve months. That's what goes to the board
2. Fibre missing or undercounted: it's the real number one
3. "Other" left as a category, in the labels or the top list
4. Arabic or misspelled categories dropped to Other
5. Counts inflated by callbacks

## Look for

- The time window tied to `today`, not a hardcoded year.
- Duplicates matched on customer, day and issue. Not on description text, which differs
  between agents.
- Spelling handled by a method (normalising, fuzzy match, the description), not a growing
  list of exact strings. `--nextmonth` has new spellings and catches the list approach.
- Arabic letter variants normalised (alef forms, taa marbuta) before matching.
- Order of keyword rules: "roaming bill" is ROAMING, "fibre down" is FIBRE.
- If they used clustering, ask how they named the clusters and whether Majid could act on
  them. Clean labels beat clever clusters here.

## The handover

Done well, it names Shazia's team as owner, says to report the last twelve months as
complaints with last year beside it, suggests fixing the dropdown and making Other need a
note, and says to watch the share of Other as an early sign of a new product.
