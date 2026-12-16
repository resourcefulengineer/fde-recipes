# Review notes: recipe 16

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/handover/handover.py`: handover(state, shift, summarise, equipment)
- `exercise/evals/mine.json`: their own cases

## Run

- `python3 recipes.py 16 eval`
- `python3 recipes.py 16 eval --nextweek`

The untouched starter scores 6/19, and 4/11 on --nextweek.

Also read `exercise/customer/summariser.py` for the model's habits and
`exercise/customer/week.json` for what a week of logs looks like.

## Worst first

1. A safety item dropped from the handover, by the summariser's "minor" filter, by a
   context limit, or by treating "cleared" as closed. This is the audit finding.
2. A safety item marked as ordinary, so it isn't at the top
3. Fixed kit coming back: the next duty manager sends someone to look at a working belt
   loader, and stops trusting the handover
4. "This shift" on something three shifts old
5. Old notes, and a handover longer than one screen

## Look for

- State they own: open items with their number, first shift, and whether they're safety.
  Last shift's prose is never fed back into the model.
- Closures matched by number or by what people call the kit (equipment.json), not a
  hardcoded list of this week's aliases.
- Safety from Deepa's words as well as the tag, and once safety, always safety.
- Safety closed only by "signed off by <name>".
- Kit that fails again coming back with its original date.
- The summariser used, if at all, only for this shift's notes.

## The handover

Done well, it names one duty manager who owns the rules (what counts as safety, the kit
list) even though five rotate, says how a new piece of kit gets added to equipment.json,
and gives Graham the number for the regulator: safety items open at each handover, and
none lost between shifts.
