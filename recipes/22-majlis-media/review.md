# Review notes: recipe 22

For Claude, reviewing a learner's work with the recipe-review skill.

This is a written recipe. The checks only test structure and whether the right facts are
mentioned. Say so. Your review is the real grade: would Shaikha reply "yes" to this note,
and would Hannah's newsroom be fine reading it?

## What the learner edits

- `exercise/note.md`: the note re-agreeing the success number
- `exercise/evals/mine.json`: their own checks

## Run

- `python3 recipes.py 22 eval`
- `python3 recipes.py 22 eval --forwarded`

Also read `exercise/evals/checks.json` for what's tested.

## Worst first

1. Still working to the old number, or to both numbers. Two targets means no target, and
   the team keeps building the carousel
2. A new number with no value for today, or one nobody can measure yet (no tracking)
3. Breaking the newsroom's rule: sign-up prompts on breaking news or public safety
4. Nothing dropped. A new number with the whole old plan is a bigger project, not a
   re-pointed one
5. Everything else: length, jargon, no date for the decision

If the note is still the untouched starter, say so in one line, name the worst line in it
("To: Majed"), and stop there. Don't invent praise.

## Look for

- Addressed to Shaikha, asking her for one decision by one date.
- Old number named and retired, not quietly left in.
- New number defined exactly (trial sign-ups per 1,000 article views), today's value with
  its period (0.9, last eight weeks), a target, and who reports it (Varun).
- Tracking work first, and honest that until it lands the number can't be attributed.
- The drops tied to the reason: the carousel was built for page views.
- Written so it survives being forwarded: no dashboard words, no blaming Majed, the video
  desk told what happens to their clips, the editors told headlines aren't touched.

## The handover

Done well: Varun owns the number and reports it weekly; the tracking is documented so it
survives him; and the note itself is the record of what was agreed, in case the sponsor
changes again.
