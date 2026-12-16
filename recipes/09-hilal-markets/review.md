# Review notes: recipe 09

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/forecast/forecast.py`: the forecast
- `exercise/evals/mine.json`: their own checks

## Run

- `python3 recipes.py 09 eval`
- `python3 recipes.py 09 eval --nextyear`

Also read `exercise/evals/scoring.py` for the metric, and `harness.py` for what history the
forecast sees in each mode (it's cut off at the ordering day).

## Worst first

1. A forecast trained on stockout days as if they were demand: it orders for empty shelves
   again, on exactly the products that lost customers
2. A store or product forecast at zero, or close to it (no order at all)
3. Ramadan matched by Gregorian date instead of its own calendar
4. A Ramadan lift applied to products that don't have one (detergent, water)
5. Everything else, including small weekly errors

## Look for

- Stockout days excluded or treated as a floor, using `closing_stock == 0`. Not "replace
  with the average", which still drags the lift down.
- Alignment by day of Ramadan from `ramadan.csv`, including the stock-up week before it.
- Lift learned per product and applied to each store's current level, so a new store gets a
  forecast and growth is picked up.
- Nothing hardcoded for a specific year, store or date. `--nextyear` has a new store and new
  stockouts, and catches most of it.
- Whether the learner says what happens if Ramadan starts a day off the table.
- Their own checks: do any carry `"mode": "nextyear"`? That's the only way to test Isa Town
  or the 2027 stockouts from `mine.json`.

If the work is the untouched starter (6/17, empty `mine.json`), say so in one line, skip the
praise, and point them at the stockouts: what Priya said about closing stock zero.

## The handover

Done well, it names Priya as owner, ties the run to the 28 December dates order, explains to
the buyers why the forecast is higher than last year's sales, and asks the warehouse to keep
counting closing stock, because the whole correction depends on it.
