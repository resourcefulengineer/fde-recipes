<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 09. Hilal Markets wants a Ramadan demand forecast

*"Your neighbourhood, stocked."*

Hilal Markets runs three supermarkets in Bahrain. Ramadan is their biggest month, and every
year the buying team gets it wrong: too little of one thing, pastry in the bin by Eid. The
commercial director wants a proper forecast this time. The demand planner has two years of
daily sales. The sales are the problem.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 09 call     # interview the customer
python3 recipes.py 09 eval     # see the forecast fail, then fix it
```

Then come back. Everything below gives the answers away.

## The people

- **Simon, commercial director.** Lost customers to the hypermarket last Ramadan and wants
  them back. Has a supplier deadline he hasn't mentioned yet.
- **Priya, demand planner.** Runs the forecast in a spreadsheet, alone. Knows exactly why
  it's wrong, if you ask the right questions.

## 1. The call

Simon has the ask and the deadline. Priya has the data and every reason it lies.

| Ask | Who | What you learn |
|---|---|---|
| "What happens if you do nothing?" | Simon | Run out, and customers do their whole shop at the hypermarket |
| "When do you need the forecast by?" | Simon | The dates order goes in by 28 December. Six weeks' lead time |
| "How does the forecast handle Ramadan moving each year?" | Priya | It doesn't. It copies the same week last year. Ramadan is eleven days earlier every year |
| "Did you run out of anything last Ramadan?" | Priya | Cordial in Manama and Riffa from about day five, dates in Riffa. Sales show what sold, not what people wanted |
| "What happens in the week before Ramadan?" | Priya | Families stock up on dates and cordial |
| "Do all the stores have history?" | Priya | Muharraq opened in October 2025. It has never had a Ramadan |
| "Does everything sell more in Ramadan?" | Priya | No. Dates, cordial and pastry a lot, laban a little, detergent and water not at all |
| "Who runs this after we've gone?" | Simon | Priya. On her laptop |

> **Ask this out loud:** "Did you run out of anything last time?"

Every forecast built from sales has this hole. A sale only happens when there's something on
the shelf, so the busiest days of last Ramadan look quieter than they were. Ask about
stockouts before you look at a single number.

Then Simon comes back twice. First: can it set the promotion prices? Then: a live dashboard
for store managers. Both are traps. Pricing is its own model, with its own data and its own
fights with suppliers, and the dashboard doesn't change a single number in the order that
goes in on the 28th. "Not before the order, and here's why."

**What you now know:** this isn't a forecasting-model problem. Any model trained on the
sales file learns last year's stockouts and last year's dates. The work is in what you feed
it.

## 2. First access

```bash
python3 recipes.py 09 eval
```

The eval replays the forecast Priya would have run on 15 December 2025, two weeks before the
dates order went in, and scores it against what customers would have bought in Ramadan 2026
with full shelves. The data is simulated, so the harness knows. Each failure names the store
and product: MNM is Manama, RIF is Riffa, MHQ is Muharraq.

```
Score: 6/17

Failures, grouped
   3  ramadan_shift             F07, F08, F09
   3  stockouts                 F10, F11, F12
   3  new_store                 F15, F16, F17
   2  stock_up_week             F13, F14
```

The six that pass are detergent, water, and laban, which lifts only a little in Ramadan. Here is
cordial in Riffa, last Ramadan, from the two files:

```
sales.csv   2025-03-06,RIF,CORDIAL,59
stock.csv   2025-03-06,RIF,CORDIAL,0
sales.csv   2025-03-07,RIF,CORDIAL,64
stock.csv   2025-03-07,RIF,CORDIAL,0
```

59 sold, nothing left. Demand that day was higher than 59, and the file can't say by how
much. Copy it into this year's forecast and you order for empty shelves again.

**Fix the order by harm.** The stockout series are the ones Simon lost customers over, and
the new store is getting a forecast of zero, which means no order at all. Both are worse
than a forecast that's off by eleven days on pastry.

## 3. The build

Three changes, each from the call. The scores are real runs.

**Fix 1: line up on Ramadan, not on the date. 6/17 to 11/17.**

Instead of "the same weekday last year", use "the same day of Ramadan last year", from
`ramadan.csv`. The stock-up week moves with it. The shift and stock-up failures go. The
stockouts and the new store don't: last year's empty shelves are still in the numbers, and
Muharraq has no last year.

**Fix 2: learn the lift, not the sales. 11/17 to 14/17.**

```python
ratios[(sku, (d - first).days)].append(u / (base * dow[s][d.weekday()]))
```

For each product and each day of Ramadan, how much higher are sales than that store's
normal level just before? Pool it over stores and years. Then the forecast is the store's
level now, times the weekday pattern, times the lift for that day. Muharraq gets a forecast
from the other stores' lift and its own level. Growth comes for free, because "now" is the
last eight weeks, not last year.

F10, F11 and F16 still fail. All three are cordial. Both stores ran out last Ramadan, so the
learned lift is too low, and the new store inherits it.

**Fix 3: don't learn from empty shelves. 17/17.**

```python
empty = {(r["date"], r["store"], r["sku"]) for r in stock if r["closing_stock"] == 0}
```

Leave out every day the shelf ran empty. The lift comes from days when customers could buy
what they wanted, and there are enough of those: the first days of last Ramadan, and all of
the one before.

**Then the real order.**

```bash
python3 recipes.py 09 eval --nextyear
```

This replays the same run a year on, on 15 December 2026, for Ramadan 2027, which starts ten
days earlier again. In 2026 the pastry supplier failed in all three stores, Muharraq ran out of
dates, and a fourth store opened in Isa Town in September. If this fails after the 17 pass,
you fixed last year, not the method.

The whole thing: [`solution/forecast.py`](solution/forecast.py).

## 4. The handover

- **Owner:** Priya, who already owns the spreadsheet. She runs it, she trusts it, or it
  doesn't get used. Walk her through one product by hand before you leave.
- **The date that matters:** the dates order, 28 December. Run it two weeks before, so there's
  time to argue with it.
- **What to tell the buyers:** the forecast is demand, not last year's sales. Where the shelf
  ran out, it's higher than anything in the sales file, on purpose.
- **What breaks it:** a stockout nobody records. If closing stock isn't counted, the empty
  days look like normal ones. Ask the warehouse to keep the count going through Ramadan.
- **Moon sighting:** if Ramadan starts a day off the table, the forecast is a day off. Update
  `ramadan.csv` on the night and re-run the daily store orders, not the dates order.
- **The number for Simon:** days a top product was out of stock in Ramadan, per store. Last
  year cordial was out from about day five. Write down this year's.

## Write your own

The 17 checks cover the series we picked. Priya mentioned others. Add checks to
`exercise/evals/mine.json`: see `exercise/evals/scoring.py` for the format and
[`solution/mine.json`](solution/mine.json) for four examples. Your checks run in the default
eval. Add `"mode": "nextyear"` to one to run it in `--nextyear` instead, which is where Isa
Town and the 2027 stockouts are.

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 09"**: Claude plays Simon and Priya. You type
  anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 09"**: Claude runs the evals, reads your code and reviews it like a
  senior FDE, without handing you the solution.

## Practise this live

We run a discovery call like this one live, and you call the questions.

- **Free Lightning Lesson, Tue 22 Dec 2026, 17:00 UTC:** [Live FDE discovery call: find the facts the customer hides](https://maven.com/p/9c3679/live-fde-discovery-call-find-the-facts-the-customer-hides?utm_source=fde-recipes)
- **Free Lightning Lesson, Tue 5 Jan 2027, 17:00 UTC:** [Hiring FDEs and knowing what level they're at](https://maven.com/p/77fb3b/hiring-fd-es-and-knowing-what-level-they-re-at?utm_source=fde-recipes)
- **The course:** [FDE Practice: The Customer Half of the Job](https://maven.com/mfaz/fde-customer-half?utm_source=fde-recipes). A simulated customer you talk to freely, scope defended live, and a debrief with us.

---

[resourcefulengineer.com](https://resourcefulengineer.com/?utm_source=fde-recipes) ·
[guides](https://resourcefulengineer.com/guides/?utm_source=fde-recipes) ·
[field notes](https://resourcefulengineer.com/blog/?utm_source=fde-recipes)
