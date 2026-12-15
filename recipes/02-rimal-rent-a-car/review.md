# Review notes: recipe 02

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/triage.py`: the triage rules and thresholds
- `exercise/evals/mine.json`: their own returns

## Run

- `python3 recipes.py 02 eval`
- `python3 recipes.py 02 eval --night`

Also read `exercise/evals/checks.py` for what's tested and `exercise/customer/returns.json`
for what the vendor's model outputs.

## Worst first

1. A dark photo deciding anything: flagging a shadow (a dispute) or clearing a car nobody saw (a write-off)
2. Flagging damage already on the checkout sheet, or pointing the counter at it
3. Missing glass damage: a chip becomes a windscreen
4. Clearing a car with a side that was never photographed
5. Flagging wear and tear under 2 cm

Anything that charges a customer, or estimates a repair cost, is out of scope and should be
called out as a problem even if every check passes.

## Look for

- Dark photos excluded before scoring, not after. A dark photo with a low score is not a clean panel.
- Glass detected by kind (window, windscreen, glass), not by the one word "windscreen".
- The size rule skipped for glass.
- Checkout-sheet matching that survives case and spacing differences.
- Thresholds as named constants with a comment saying who said so. Someone will retune them.
- A reason a person at the counter can act on: which panel, which photo.

## The handover

Done well, it names Divya (thresholds, the person queue) and Hamad (disputes), uses the
AED 310,000 of write-offs as the number to beat without letting disputes rise, says what a
jump in "send a person" means, and keeps charging out of scope.
