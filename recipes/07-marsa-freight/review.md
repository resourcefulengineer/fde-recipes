# Review notes: recipe 07

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/reader/extract.py`: field extraction and the review rules
- `exercise/evals/mine.json`: their own cases

## Run

- `python3 recipes.py 07 eval`
- `python3 recipes.py 07 eval --nextbatch`

Also read `exercise/evals/checks.py` for how a case is scored, and look at a few scans in
`exercise/customer/scans/` and `exercise/evals/nextbatch/`.

## Worst first

1. A document that should have gone to a person going straight in: low confidence, an
   unreadable character, an amended declaration, over a million riyals
2. A field going in wrong with no doubt raised: a Hijri year read as Gregorian, a date read
   month first, a dollar amount filed as riyals
3. Clean documents sent to review (costs six minutes each, not a fine)
4. Everything else

## Look for

- Digit normalisation before any matching, covering both Arabic-Indic (U+0660) and Persian
  (U+06F0) digits and the Arabic thousands and decimal marks.
- Hijri converted with the customer's month table, not a formula they invented. Dates past
  the table should go to review, not crash or guess.
- "Year first" decided by the shape of the number, not by which label it sat next to.
- The million-riyal rule applied after converting the currency.
- Review reasons a clerk can act on ("dates disagree"), not "low confidence".
- Rules Huda can change (the 0.8 floor, the million) kept as named constants, not buried.
- Overfitting: special cases for specific declaration numbers or importers. `--nextbatch`
  catches most of it.

## The handover

Done well, it names Huda as the owner of the review rules, says what number to watch
(weekly review volume) and what number matters (wrong declarations reaching customs, counted
from fines), and says what happens when the Hijri table runs out.
