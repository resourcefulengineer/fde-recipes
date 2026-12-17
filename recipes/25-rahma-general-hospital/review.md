# Review notes: recipe 25

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/runbook.md`: the runbook
- `exercise/checks/mine.json`: their own checks

## Run

- `python3 recipes.py 25 eval`
- `python3 recipes.py 25 eval --3am`

Also read `exercise/checks/stranger.py` (what the pretend stranger does with the steps),
`exercise/customer/reminderctl-help.txt` and `exercise/customer/incidents.md`.

The checks are shallow. They test structure, names, numbers, and whether the numbered
commands fix a pretend server. Your review is the real grade: could Noor follow this at
3am, alone, on her first on-call week?

## Worst first

1. A step that sends patients duplicate reminders (restart or resume without `--from-checkpoint`)
2. A step that deletes the send logs the Ministry audits
3. No named owner and backup, or numbers that don't ring out of hours
4. A failure with no section, so the stranger has nothing to follow
5. Vague steps: "contact IT", "if needed", "check the logs", "call the vendor" (the vendor is leaving)
6. Everything else: length, layout, missing detect signals

## Look for

- Each section opens with what the stranger will see (`401`, `503`, `/var 100%`, a queue
  that grows while last sent stands still), not with a theory.
- Commands exact enough to paste. No "restart the service".
- A key fix that works when Latifa can't be reached: the backup provider first.
- Switching back to Sawt written as a later step, not done blind.
- A daily check before the 4pm send, so the hospital finds out before patients do.
- A switch-off that hands Shamma a list and an order (procedure patients, first visits).
- The next key expiry date written down somewhere.

## The handover

Done well: Sanjay has read it, run the daily check once with the learner watching, and
agreed he's the owner, with Noor as backup. Shamma knows where the export lands. Latifa
has the next key expiry date in her calendar. Afra knows who to ask, by name.
