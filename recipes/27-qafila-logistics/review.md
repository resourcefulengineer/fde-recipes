# Review notes: recipe 27

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/value/value.py`: the calculation, `compute(before_rows, after_rows)`
- `exercise/value/mine.json`: their own small before-and-after cases

## Run

- `python3 recipes.py 27 eval`
- `python3 recipes.py 27 eval --nextyear`
- `python3 exercise/value/value.py` from the recipe folder, to see the figures

Also read `exercise/checks/checks.py`: the made-up cases each isolate one fact from the call.

## Worst first

1. A number that's wrong in the customer's favour and would fall apart in finance's hands
   (revenue, a new warehouse counted, peak weeks in): it costs trust at the renewal
2. Fuel at billed prices: it measures the pump price, not the tool
3. Hardcoded answers: "Jubail" by name, a list of peak dates, a fixed number of weeks.
   `--nextyear` shows these
4. Crashes on the old export format
5. Everything else: rounding, layout, naming

## Look for

- Like for like done by rule (warehouses in both periods), not by name.
- Peak as a rule ("week starts on or after 15 November"), not a list of dates.
- Diesel at one price for both years, and the price in one named constant.
- Annualising by the number of normal weeks actually in the data.
- Names normalised before comparing ("DAMMAM" and "Dammam").
- The output says which warehouses it compared, so Victoria can see the scope.

## The handover

Done well: Victoria gets one number, the method in a paragraph (like for like, normal weeks,
1.79 a litre, SAR 38 an hour), and the script to rerun it. Nouf owns running it each
quarter from her weekly export, so next renewal has a baseline. Turki knows why it differs
from his deck's number, and that it's the one that gets signed.
