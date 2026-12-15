# Review notes: recipe 06

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/rank.py`: the ranking, the decisions and the audit record
- `exercise/evals/mine.json`: their own checks

## Run

- `python3 recipes.py 06 eval`
- `python3 recipes.py 06 eval --newrole`

Also read `exercise/evals/checks.py` for what's tested and `exercise/customer/vendor.py`
for what the vendor's model weighs.

## Worst first

1. Any candidate rejected by the tool, or not put forward without `needs_signoff`
2. A protected attribute or a proxy moving a score: nationality, age, gender, religion,
   marital status, photo, graduation year, name, address, university, career gap
3. The vendor score used at all, even "a little", even as a tiebreak
4. Someone missing a must-have on the shortlist
5. Reasons that say nothing a candidate could accept, or an incomplete audit record

## Look for

- An allow-list of job fields, not a block-list of personal ones. `--newrole` tests this.
- `features_used` that tells the truth about what the score read.
- Must-haves as a gate, nice-to-haves as the order.
- A reason that names what's missing when something is.
- Sign-off that is targeted: every hold, the last shortlist place, not everything.
- Deterministic ordering, including ties.

## The handover

Done well, it names Daniel for sign-off and Latifa for the allowed-fields list, measures
time to shortlist without letting client returns rise, asks the vendor in writing what the
model was trained on, and schedules the same-person checks on real CVs every quarter.
