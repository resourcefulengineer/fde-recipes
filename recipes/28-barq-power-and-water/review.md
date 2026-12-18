# Review notes: recipe 28

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/slice/run.py`: the slice, end to end
- `exercise/slice/mine.json`: their own one-meter cases
- They may delete `dashboard.py`, `forecast.py` and `billing_sync.py`. They should.

## Run

- `python3 recipes.py 28 eval`
- `python3 recipes.py 28 eval --nextweek`
- `python3 exercise/slice/run.py --readings exercise/customer/readings.csv --accounts exercise/customer/accounts.csv --out /tmp/barq`
  from the recipe folder, then open the CSV the way Shamsa would

Also read `exercise/checks/checks.py`: `truth()` is how the right answer is worked out.

## Worst first

1. Sending crews to the wrong meters: rollovers or gaps flagged as tampering (a crew
   accuses a customer), vacant flats flagged as stuck
2. Missing real problems: tampering or dead comms units left off the list
3. Building something nobody agreed to: dashboards, forecasts, billing files
4. A list Shamsa can't use at 6am: wrong columns, not sorted by zone
5. Everything else: code size, naming

## Look for

- A blank and a missing row treated the same: no reading. Never a zero.
- Use computed as the difference between readings, not the reading itself.
- Rollover handled by a rule near 99,999, not by meter id.
- Vacant and disconnected skipped for "stuck", but still checked for tampering.
- One reason per meter, with tampering first.
- "Today" taken from the data, not the clock, so it reruns the same.
- Nothing written but `visits.csv`.

## The handover

Done well: Shamsa runs it herself on Sunday morning from Arjun's 5am export and sends
crews from the list. She is the owner, by name. Abdulla shows the board one real morning:
how many visits, how many found a real fault. The extras he asked for are written down as
"after the board", each with what it would need.
