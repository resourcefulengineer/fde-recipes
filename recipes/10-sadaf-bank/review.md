# Review notes: recipe 10

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/classifier/classify.py`: which scheme, which category
- `exercise/evals/mine.json`: their own checks

## Run

- `python3 recipes.py 10 eval`
- `python3 recipes.py 10 eval --nextquarter`

Also read `exercise/customer/categories.md` (the two schemes), `exercise/customer/mapping.json`
(IT's table) and `exercise/classifier/vendor_model.py` (what the model can and can't do).

## Worst first

1. Fraud reported as anything but FRAUD in H2: it's what the regulator rejected
2. Complaints in the wrong scheme: closed date used instead of received date
3. DIGITAL complaints left in SERVICE
4. Arabic complaints trusted to the vendor model's label
5. Small per-category misses

## Look for

- The scheme chosen by `received`, with the cut-over date in one named constant.
- The new category worked out from the text first, then folded back for H1. Not the old
  label pushed forward through a mapping that can't split.
- Fraud checked before cards, because fraud complaints mention cards.
- H1 fraud folded back correctly: card fraud to CARDS, scam transfers to ACCOUNTS.
- Arabic handled without trusting the vendor's confidence number.
- Overfitting: rules copied from exact sentences in the data. `--nextquarter` is worded
  differently and catches most of it.

## The handover

Done well, it names Karim as owner of the category rules, sets a per-category check before
every return, tells IT the mapping can't represent a split, and tells the vendor its
confidence is meaningless for Arabic.
