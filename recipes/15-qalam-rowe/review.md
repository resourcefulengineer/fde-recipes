# Review notes: recipe 15

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/search/search.py`: search(user, query, index, walls, users)
- `exercise/evals/mine.json`: their own searches

## Run

- `python3 recipes.py 15 eval`
- `python3 recipes.py 15 eval --today`

The untouched starter scores 6/17, and 2/7 on --today.

Also read `exercise/customer/search_index.py` for what the vendor returns (total, acl,
notes in snippets) and `exercise/evals/checks.py` for the five things every search is
checked for.

## Worst first

1. A walled document shown to someone outside the team, partners included. Opposing sides
   of one deal seeing each other's files is the breach the wall exists to stop.
2. A screened lateral seeing their old firm's matter
3. A snippet or title naming a matter the person can't see
4. A count or an empty-results message that says something exists
5. Over-hiding: a document someone may see, missing. It sends them back to asking around,
   which is how walls get broken.

## Look for

- Permissions from the live register on every search, not the index's acl. The acl is
  from 2am and gives partners everything. Patching it passes the base cases and fails
  --today.
- Screens checked before anything else, on open matters too.
- Filtering before counting. total and the message describe only what was shown.
- One message for "nothing matched" and "everything was walled".
- Notes kept out of snippets, or matter names redacted. Dropping them is simpler and safer.
- A matter missing from the register (D-14, M-233) treated as closed, not open.

## The handover

Done well, it names Kiran as owner and Fiona as the person who decides who sees what (the
two must not be the same), says how a new wall reaches search (it already does, on the
next search, and why that matters), and what's logged: who searched what, so Fiona can
audit. It tells Sameer that partners are walled too, in writing.
