<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 27. Qafila Logistics wants the renewal signed

*"Moved on time. Qafila."*

Qafila Logistics runs last-mile delivery out of the Eastern Province of Saudi Arabia. Six
months ago they started using your routing tool. The dispatchers love it, the VP of
operations loves it, and the renewal is in January. Finance wants a number before they
sign. Turki's team already has a number in the QBR deck. Whether it survives the
finance director is what the call is for.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 27 call     # interview the customer
python3 recipes.py 27 eval     # see the number fail, then fix it
```

Then come back. Everything below gives the answers away.

## The people

- **Turki, VP operations.** Bought the tool, believes in it, thinks the renewal is a
  formality.
- **Nouf, operations analyst.** Owns the weekly ops export. Knows every odd week in it.
- **Victoria, finance director.** Signs the renewal. Doesn't sign decks. Has a method, if you
  ask for it.

## 1. The call

Turki opens with the ask. Nouf has the data and Victoria has the rules, and neither volunteers
anything.

| Ask | Who | What you learn |
|---|---|---|
| "What did you measure before go-live?" | Turki | Nothing. There's no baseline |
| "Who signs the renewal, and by when?" | Turki | Victoria, by 10 January |
| "What number would you accept, and how would you calculate it?" | Victoria | Cost per delivery, like for like, normal weeks, times this year's deliveries, for a year. Not revenue |
| "How should fuel be costed, given prices changed?" | Victoria | Diesel went from 1.66 to 1.79. Price both years at 1.79 |
| "What does an hour of driver time cost?" | Victoria | SAR 38, fully loaded |
| "Has anything changed in the network? New sites?" | Nouf | Jubail opened in August. It isn't in last year's data |
| "When is peak, and how does finance treat it?" | Nouf | Second half of November. Left out of every KPI |
| "Where does last year's data come from?" | Nouf | The old TMS: names in capitals, dates DD/MM/YYYY |

> **Ask this out loud:** "Victoria, if you had to work out what this tool saved, how would you
> do it? I'd rather build your number than defend mine."

Then Turki asks twice for more. First: a live savings dashboard for the board. Then: a
forecast of next year's savings. Both are traps. The renewal needs one number that Victoria
will sign by 10 January. A dashboard of a number nobody has agreed spreads the problem to
the board, and a forecast built on no baseline is a guess. The right answer is "after
Victoria signs, and here's why".

**What you now know:** the job isn't proving the tool works. It's computing the number
finance already knows how to check, with every change that isn't the tool taken out.

## 2. First access

```bash
python3 recipes.py 27 eval
```

```
Score: 4/12

Failures, grouped
   1  deliveries counted            REAL
   1  cost per delivery, before     REAL
   1  cost per delivery, after      REAL
   1  the number for finance        REAL
   1  new warehouse left out        V-NEW
   1  closed warehouse left out     V-SHUT
   1  peak weeks left out           V-PEAK
   1  diesel at today's price       V-FUEL
```

Two kinds of check. `REAL` runs your `compute()` on last year's and this year's exports
and compares against the figure Victoria would get. The `V-` checks are small made-up weeks,
each with one thing from the call in it, so a failure names the fact you missed. Three pass
on the starter: it already prices driver time at SAR 38 and scales by the weeks in the data,
and `V-OLD` passes only because the starter never reads names or dates. It's a guard: it
fails the moment you start matching warehouses without normalising them. The starter's real
number:

```
REAL  the number for finance  FAIL  got 523608.0, finance would get 665,536.38: looks like
      you counted a warehouse that didn't run in both periods and kept the White Friday peak
      weeks in and used fuel as billed, at two different diesel prices
```

The deck's number is too *low*. Jubail is new and inefficient and drags this year's cost
up. Diesel went up, so fuel in riyals hides the litres saved. Peak weeks are chaos in both
years. None of those is the tool. Confounders don't only flatter you; here they hide
SAR 140,000 a year of real saving. A careful number can be good news.

**The order to fix them in isn't the order of the counts.** All four `REAL` failures come
from three mistakes. Fix the mistakes, not the rows, and start with the one Victoria would
spot first: fuel in riyals at two prices.

## 3. The build

Four changes, each from the call. The scores are real runs.

**Fix 1: diesel at today's price. 4/12 to 5/12.**

```python
DIESEL_SAR_PER_LITRE = 1.79
...float(r["fuel_litres"]) * DIESEL_SAR_PER_LITRE
```

Litres, not riyals. Otherwise you're measuring the pump price.

**Fix 2: leave peak out. 5/12 to 7/12.**

Any week starting on or after 15 November is White Friday peak, and finance leaves it
out of every KPI. That needs dates, and last year's are `07/09/2025`, day first, from the
old TMS. Parse both formats.

**Fix 3: like for like. 7/12 to 6/12.**

Keep only warehouses that ran in both periods. The score goes *down*: the main run now
crashes with a division by zero. Last year's export says `DAMMAM`, this year's says
`Dammam`, so no warehouse is in both. Nouf told you this on the call. Fixing one thing
broke another, which is normal; it's why you run everything every time.

**Fix 4: same warehouse, same name. 12/12.**

```python
name = lambda r: r["warehouse"].strip().title()
both = {name(r) for r in before_rows} & {name(r) for r in after_rows}
```

The number for finance: **SAR 665,536 a year**, from SAR 13.30 to SAR 11.50 per delivery
across Dammam and Khobar, normal weeks only, at today's diesel price.

**Then next year.**

```bash
python3 recipes.py 27 eval --nextyear
```

The same calculation against a 2027 export: Jubail is settled, Hofuf has opened, and peak
falls on different dates. A version that passes 11 of 12 today by excluding `"Jubail"` by
name and listing this year's peak dates drops to 8/12. If `--nextyear` fails after the main
run passes, you fixed this renewal, not the measure.

The whole thing: [`solution/value.py`](solution/value.py).

## 4. The handover

The script is the instrument. The renewal is the first reading, not the last:

- **Victoria gets:** one number, one paragraph of method (like for like, normal weeks, diesel
  at 1.79, driver time at SAR 38), and the script. She can rerun it.
- **Owner:** Nouf, by name. She runs it each quarter from her weekly export, so next
  renewal starts with a baseline instead of an argument.
- **Tell Turki:** the honest number is higher than his deck's, and it's the only one Victoria
  will sign. Next time, write the baseline down before go-live.
- **What's not in it:** late deliveries, customer satisfaction, dispatcher overtime. All
  real, none needed for this signature. Write them down as next quarter's question.

## Write your own

The checks test what we thought of. Write small cases for what they don't: two new
warehouses at once, a week that starts on 14 November, a warehouse with a trailing space.
Add them to `exercise/value/mine.json` with the answer you worked out by hand; the format
is at the top of `exercise/checks/checks.py`, and there are two examples in
`solution/mine.json`. See also [writing evals](../../guides/writing-evals.md).

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 27"**: Claude plays Turki, Nouf and Victoria. You type
  anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 27"**: Claude runs the evals, reads your code and reviews it like a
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
