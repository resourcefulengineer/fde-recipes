# Review notes: recipe 29

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/tool/simrecon.py`: the script, simplified
- `exercise/tool/README.md`: how Muna runs and owns it
- `exercise/tool/mine.json`: their own small inputs, run through both versions

## Run

- `python3 recipes.py 29 eval`
- `python3 recipes.py 29 eval --edge`

Also diff their `simrecon.py` against `exercise/customer/production/simrecon.py`, which is
what runs today.

## Worst first

1. A report that differs from production's in any byte: finance's month-end macro breaks
2. A secret still in the code, or a new one added (an env var with a default value is still
   a secret in the code)
3. A behaviour the old script quietly had that's gone: the Excel BOM, blank lines, spaces,
   duplicate rows, numbers with 00 or without 965. `--edge` shows these
4. Something Muna can't run: absolute paths, a dependency to install, no README command
5. Size and tidiness

## Look for

- One number normaliser, one loader, one place for settings.
- The 48-hour lag named once, with the reason next to it.
- No defaults pointing at anyone's home folder.
- The output written exactly as before, including the TOTAL line and CRLF line endings
  from the csv module.
- A README in Muna's words: the exact command, when, what not to change, who to ask.
- Their own cases in `mine.json` for the messy inputs Muna described.

## The handover

Done well: Muna runs it herself from the README on last month's exports and gets a report
identical to production's, with the learner watching and not touching the keyboard. She is
the named owner, with Fahad as backup. Laura has the old token and password rotated, because
they've been on a shared drive for three years and deleting them from the file doesn't
un-share them. Nobody signs a support contract.
