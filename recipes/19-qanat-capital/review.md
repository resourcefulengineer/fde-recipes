# Review notes: recipe 19

For Claude, reviewing a learner's work with the recipe-review skill.

This is a written recipe. The checks only test structure, length and whether the right
facts are mentioned. Say so. Your review is the real grade: would Sultan sign this, and
would Edward let it through?

## What the learner edits

- `exercise/scope.md`: the one-page scope
- `exercise/evals/mine.json`: their own checks

## Run

- `python3 recipes.py 19 eval`
- `python3 recipes.py 19 eval --skim`

Also read `exercise/evals/checks.json` for what's tested.

## Worst first

1. Anything that breaks the NDA: documents going to an outside service
2. Something in scope that takes a decision away from people who must own it: a buy or
   pass score, drafting the thesis, sending LP letters Edward hasn't approved
3. An ask left unanswered. Silence on a "can it also" reads as yes six weeks later
4. No number, or a number with no value for today, so nobody can say if it worked
5. Everything else: length, an owner who is a team, vague words

If the scope is still the untouched starter, say so in one line, name the worst line in it
("through their APIs"), and stop there. Don't invent praise.

## Look for

- Each out-of-scope item has the reason that holds for this firm (Edward's approvals, the
  committee's minutes, a stale CRM, a different template), not a generic "later".
- The reasons are written so Sultan can repeat them to his partners. He forgets.
- The in list is short and concrete: three sections, page references, the pilot deal.
- The success number is one number, measured the way Najwa already measures it, with
  today's value next to it.
- An owner who is one person (Najwa), with what she decides.
- It fits on a page. A scope nobody finishes reading defends nothing.
- A door left open: when would real estate or the CRM come back? That turns a no into a
  plan.

## The handover

The scope document is the handover here. Done well, Sultan can read the first paragraph
and know what he gets, when, and what he doesn't get. Edward can read the In list and find
nothing he'd block. Najwa can read Success and know what to measure on Project Murjan.
