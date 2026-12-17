# Review notes: recipe 20

For Claude, reviewing a learner's work with the recipe-review skill.

This is a written recipe. The checks only test structure and whether the right facts are
mentioned. Say so. Your review is the real grade: would Farhan start his assessment on this
plan, and could Amal hold the team to its dates?

## What the learner edits

- `exercise/plan.md`: the migration and identity plan
- `exercise/evals/mine.json`: their own checks

## Run

- `python3 recipes.py 20 eval`
- `python3 recipes.py 20 eval --scan`

Also read `exercise/demo/stack.md` (the demo's real setup) and
`exercise/evals/checks.json` for what's tested.

## Worst first

1. Applicant data leaving the country: any part of the demo still calling out, "for now",
   or the 40 real sample applications left in our Frankfurt bucket
2. Local accounts instead of Hawiya. That's a second identity store nobody will clean up
3. A model that isn't on the approved list. A quarter's delay, found in week five
4. Dates that skip the six-week assessment or put a change outside the Thursday window
5. A rollback that can't work ("redeploy the previous version" of a first release)

If the plan is still the untouched starter, say so in one line, name the worst line in it
("Keep using the hosted API for now"), and stop there. Don't invent praise.

## Look for

- Every row of `exercise/demo/stack.md` accounted for, not just the four Farhan saw.
  Moved, replaced or removed, each one.
- Logs and backups named in residency. Error tracking is where request bodies leak.
- Roles mapped to Hawiya groups, and what happens when someone leaves.
- A plan that's honest about 1 March: the assessment is the long pole, and what happens
  if it slips.
- Switching models changes the answers. Do they re-run the demo's applications on the
  approved model and show Wafa the difference?
- Rollback with a person (Wafa), a trigger, and a time (the same shift). The current
  portal staying live all season is what makes rollback cheap.

## The handover

Done well: Farhan's team runs it through the Sahab service desk, named in the plan; Wafa
has a written trigger for going back to paper; and there's a date when our cloud holds
nothing of Sahil's.
