# Review notes: recipe 18

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/qa/pipeline.py`: process(call, summarise, glossary)
- `exercise/evals/mine.json`: their own cases

## Run

- `python3 recipes.py 18 eval`
- `python3 recipes.py 18 eval --nextweek`

The untouched starter scores 6/20, and 0/10 on --nextweek.

Also read `exercise/customer/qa_model.py` for what the model does with numbers and
dialect, and `exercise/customer/calls.json` for what transcripts look like.

## Worst first

1. A call kept without consent, including a branch transfer where nobody asked, or where
   the customer said they mind
2. A card number or Emirates ID kept, in the transcript or the summary, in any form
3. A complaint or dispute in Gulf dialect logged as a general enquiry: this is the
   central bank's finding
4. Everything else

## Look for

- Consent decided before anything is stored or sent to the model. A skipped call keeps
  nothing, not a redacted copy.
- Blank consent treated as "find the agent's question and the answer", and no question as
  no consent. "عندك مانع؟ ايه" read as a refusal.
- Redaction on runs of number-ish words, not a 16-digit regex: digits, words, Arabic
  digits, "for/to/won", "double five", dashes. Last four kept for cards.
- Redaction before the model sees the text, so the summary can't copy a number.
- The glossary file used, not this week's phrases typed into the code. The transcript kept
  as the customer said it; normalised text only for the model.

## The handover

Done well, it names Alya as owner of the glossary and the consent rules (with compliance
signing off changes), says what's logged when a call is skipped (the call id and why,
nothing else), and gives Faris the number for spring: share of calls checked, and
complaints logged that QA's two percent would have missed.
