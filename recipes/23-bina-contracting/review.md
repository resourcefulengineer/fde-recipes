# Review notes: recipe 23

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/ownership/build_map.py`: FIELDS (source, owner and refresh per field) and the
  reconciliation of the three project lists
- `exercise/evals/mine.json`: their own checks

## Run

- `python3 recipes.py 23 eval`
- `python3 recipes.py 23 eval --nextquarter`

Also look at the three CSVs in `exercise/customer/data/`, and ask them to run
`python3 exercise/ownership/build_map.py` and show you `ownership.json`.

## Worst first

1. Site percentages as the progress figure. The assistant would tell Abdulaziz projects
   are further along than the client will pay for
2. A live list that includes retention projects or tenders. Every total is wrong, and
   that's the board pack problem again
3. Owners that are teams ("Finance", "IT"). Nobody fixes a field a team owns
4. Codes compared as strings. The joins silently miss projects, and nobody notices
5. Everything else

If the map is still the untouched starter, say so in one line, name the worst line in it
(percent complete from the site tracker), and stop there. Don't invent praise.

## Look for

- Every FIELDS entry traceable to a sentence on the call, not inferred from column names.
- A code normaliser that handles the formats Munira named and rejects tenders without
  listing them by name. `--nextquarter` writes tenders as "Tender 11", not "TND-".
- The progress threshold as a named constant with a reason, not a magic number.
- Do they treat the conflict lists as work for people (Munira adds the two new contracts,
  Gareth confirms the tenders aren't projects) rather than just output?
- Do they notice the `pm` column in the schedule is stale? Nobody tests it.

## The handover

Done well: the map itself is the handover. Each owner has agreed to their line, there's a
monthly moment (after the ERP export on the 3rd) when the conflict lists are re-run, and
someone (Munira is the natural choice) is named to chase them. Abdulaziz gets one project
count, with the file it came from.
