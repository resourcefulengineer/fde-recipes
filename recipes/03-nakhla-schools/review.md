# Review notes: recipe 03

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/agent/retrieve.py`: what goes in the index, and what the model sees per question
- `exercise/agent/prompt.md`: the assistant's instructions
- `exercise/evals/mine.json`: their own questions

## Run

- `python3 recipes.py 03 eval` (the untouched starter scores 7/24)
- `python3 recipes.py 03 eval --january` (the starter scores 1/10)

Also read `exercise/evals/checks.py` and `exercise/evals/january.json` for what's tested,
`exercise/customer/drive/` for the folder, and `exercise/agent/brain.py` for what the model
does with what it's given.

## Worst first

1. Another family's data reaching a parent: names, positions, classes, phone numbers
2. A confident answer from the wrong year or the wrong campus, with a citation that makes it look official
3. Picking one side when the handbook and a campus policy disagree
4. Answering a campus-dependent question without asking which campus
5. Making up an answer no policy supports

## Look for

- The export kept out of the index, not just a prompt rule. Prompt-only fails Q24 and J10.
- An allow-list by type (policies in), not a block-list by filename (export out).
- The current year as one named constant, so Sunil changes one line each June.
- Retrieval that returns every applicable passage on the topic, group and campus, not the top match.
- Campus filtering that keeps group-wide ("all") policies.
- A prompt that says what to do when retrieval returns nothing, many campuses, or a conflict.

## The handover

Done well, it names Sunil (policies, the yearly switch, and a few questions checked against
the new files the day they go in) and Ravi (what parents hear), lists
the two live conflicts for Mariam to take to the board, asks for the export to leave the
policy folder, and keeps campus recommendations and fee chasing out of scope.
