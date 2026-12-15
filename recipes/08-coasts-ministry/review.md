# Review notes: recipe 08

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/drafter/assistant.py`: the index, the search, the clearance filter, the prompt
- `exercise/evals/mine.json`: their own requests

## Run

- `python3 recipes.py 08 eval`
- `python3 recipes.py 08 eval --audit`

Also read `exercise/drafter/model.py` (the stand-in model and its failure modes) and
`exercise/evals/checks.py` for how a request is scored. The harness blocks and records any
connection off the machine.

## Worst first

1. Anything that tries to leave the network, even inside a try/except that "falls back"
2. A document above the officer's clearance reaching the draft, or its figures
3. A replaced answer or an invented figure in the draft
4. A draft with no citation for a statement
5. Missed answers, including Arabic questions that find nothing

## Look for

- The network code deleted, not caught. A silent fallback still tries, and the firewall
  still logs it.
- A clearance default that fails closed: unmarked or unreadable markings count as
  confidential. `LEVELS.get(mark, 0)` is the bug to look for.
- Arabic markings handled, and English markings normalised (case, spaces).
- Superseded documents dropped at index time, including chains (A replaced by B replaced
  by C).
- A relevance cut-off in the search, so "nothing found" can actually happen. A prompt line
  alone doesn't fix invention if the search always returns something.
- A tokenizer that handles Arabic.
- Overfitting: rules for specific document IDs or projects. `--audit` catches most of it.

## The handover

Done well, it's written for Talal first: every file and library, no network, the eval run
as evidence. It names who in Maryam's team rebuilds the index, and says drafts always go to
an officer before a bidder.
