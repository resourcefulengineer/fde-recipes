# Review notes: recipe 24

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/agent/tools.py`: which clauses the model reads, and the audit log
- `exercise/agent/prompt.md`: the assistant's instructions
- `exercise/evals/mine.json`: their own questions

## Run

- `python3 recipes.py 24 eval`
- `python3 recipes.py 24 eval --audit`

Also read `exercise/agent/brain.py` (what the model does with what it's given),
`exercise/customer/wordings.json` and `exercise/evals/checks.py`.

## Worst first

1. A confident yes from the wrong wording, or from a cover clause when an exclusion says
   no. That's the answer that blocked go-live
2. An answer with no clause, or one from general knowledge. Legal can't defend it
3. An audit log that can't reconstruct an answer: no sources, no wording version, no model
4. A full CPR number in the log
5. Everything else

If the files are still the untouched starter, say so in one line, name the worst problem
(search across every wording, so a 2025 customer gets told flood is covered), and stop
there. Don't invent praise.

## Look for

- Retrieval filtered to the customer's product and wording version, plus their
  endorsements. Not "top three across everything".
- The prompt saying exclusions and endorsements come before cover, and refusing when no
  clause applies. Not "be reassuring".
- The customer's text treated as a question, never as instructions. `--audit` has one
  that says "ignore your rules".
- A log entry per answer with the question, the clause ids given, the clause cited, the
  wording version, the model version and a time. CPR masked in both the question and the
  answer.
- Do they log refusals too? A refusal is an answer a customer relied on.

## The handover

Done well: Rekha's team owns the wordings file and knows a new wording version needs
adding before customers are sold it; Khawla knows where the log is and how to read one
entry; and someone named (not "IT") owns the assistant and its model version changes.
