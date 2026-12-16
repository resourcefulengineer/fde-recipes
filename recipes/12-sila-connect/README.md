<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 12. Sila Connect wants to know what its customers complain about

*"Always on."*

Sila Connect resells broadband and mobile in Kuwait. It has ten years of support tickets,
about four thousand of them, and every quarter the board asks what customers complain about.
There's a slide for that, built by a script nobody has touched in years. The CEO wants AI to
give the real answer.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 12 call     # interview the customer
python3 recipes.py 12 eval     # see the analysis fail, then fix it
```

Then come back. Everything below gives the answers away.

## The people

- **Majid, chief executive.** Has to decide what to fix next year, and has a board on
  Thursday.
- **Shazia, customer care manager.** Knows how every one of those tickets was written,
  because she trained half the people who wrote them.

## 1. The call

Majid has the decision. Shazia has the tickets.

| Ask | Who | What you learn |
|---|---|---|
| "What happens if you do nothing?" | Majid | The slide says billing. Two billing hires later, churn hasn't moved |
| "What decision is this for, and what period matters?" | Majid | What to fix next year. Now, not 2017. DSL was switched off in 2022 |
| "How do agents fill in the category?" | Shazia | Free text. Forty agents, ten years, forty spellings |
| "What language do agents write tickets in?" | Shazia | Half the team write in Arabic |
| "What goes under 'Other'?" | Shazia | Everything, for some agents. The real problem is in the description |
| "Has the list of categories changed?" | Shazia | Fibre came in 2021 and never made the dropdown |
| "Can one complaint end up as more than one ticket?" | Shazia | A dropped call means a second ticket. Same customer, same day: one complaint |
| "Who keeps this running after we've gone?" | Majid | Shazia's team. The analyst left in 2020 |

> **Ask this out loud:** "What decision will you make with this?"

"What do customers complain about" has no answer until you know what it's for. Majid is
choosing what to fix next year, so a complaint from 2017 about a network that no longer
exists shouldn't get a vote. Ten years of data is not the same as ten years of relevance.

Then Majid comes back twice. First: can it predict which customers are about to leave? Then:
answer the tickets automatically. Both are traps. Churn prediction is a model with its own
labels and its own project, and auto-replies put words in front of customers. Neither tells
the board what to fix. "Not until we know what customers complain about, and here's why."

**What you now know:** there's no model problem here. You can't cluster your way out of a
category field with forty spellings, two languages and a bucket called "Other". The work is
cleaning what agents wrote, counting complaints instead of tickets, and asking about the
right year.

## 2. First access

```bash
python3 recipes.py 12 eval
```

```
Score: 4/11

Failures, grouped
   2  recent_window                 K09, K10
   1  spellings                     K05
   1  arabic                        K06
   1  other_bucket                  K07
   1  fibre                         K08
   1  duplicates                    K11
```

The four that pass are the dropdown names and the precision checks: when the old script says
"billing", it is billing. The problem is everything it doesn't say. Here's its top five:

```
K10  top five OTHER, BILLING, SLOW_SPEED, DSL_LINE, NO_SERVICE;
     really FIBRE, BILLING, ROUTER, SLOW_SPEED, NO_SERVICE
```

The number one complaint is "Other". Fibre, the actual number one, is missing entirely: the
2019 mapping file has never heard of it. And DSL, a network switched off four years ago, is
in the top five.

**Fix the order by harm.** The harm here is a board decision made on the wrong list. "Other"
at the top and fibre missing is what sends the money to the wrong place, so start there.
Spellings and Arabic come with it. Then the time window and the duplicates, which change the
order of what's left.

## 3. The build

Four changes, each from the call. The scores are real runs.

**Fix 1: read the description when the category says "Other". 4/11 to 5/11.** The "Other"
tickets are 646 of the 4,065, and their descriptions say exactly what's wrong. Some fibre
appears, because dropdown agents with no fibre option picked "Other".

**Fix 2: clean the category. 5/11 to 8/11.**

```python
ISSUES = [
    ("ROAMING", r"roam|تجوال"),
    ...
    ("FIBRE", r"fib(er|re)|\bont\b|ftth|الياف|فايبر"),
    ...
    ("BILLING", r"bill|invoice|charge|فاتور"),
]
```

Keywords in both languages, checked in order (roaming before billing, because agents write
"roaming bill"; fibre before outages, because they write "fibre down"). Normalise Arabic
letter forms first, so `فاتوره` and `الفاتورة` are the same word. Then `difflib`, in the
standard library, for English misspellings: `Instalation` to `installation`, `rooter` to
`router`.

And now the analysis is clean and still wrong:

```
K10  top five BILLING, FIBRE, SLOW_SPEED, DSL_LINE, ROUTER; really FIBRE, BILLING, ROUTER, SLOW
```

That's the board slide. Billing on top, over ten years.

**Fix 3: the last twelve months. 8/11 to 10/11.** Count only the 365 days before today.
Fibre goes to the top, DSL drops out, routers come in. Billing was the top complaint of the
decade, not of this year.

**Fix 4: count complaints, not tickets. 11/11.** One complaint per customer, per day, per
issue. About one ticket in eight was a callback after a dropped call, and that inflated every
count by roughly the same amount, so the order didn't change much. The numbers on the slide
did.

**Then next month.**

```bash
python3 recipes.py 12 eval --nextmonth
```

January 2027: five new agents, new spellings (`Routr`, `No srvice`, `bill shock`), new Arabic
ones (`فاتوره`, `النت بطيء`), and new ways of saying "Other" (`N/A`, `غير ذلك`). If those fail
after the 11 pass, you fixed a list of strings, not the method.

The whole thing: [`solution/top_issues.py`](solution/top_issues.py).

## 4. The handover

- **Owner:** Shazia's team. The analyst who wrote the last script left in 2020 and nobody
  touched it since. Whoever owns it now runs it before every board pack.
- **What to tell the board:** the top five for the last twelve months, as complaints, with
  last year's next to it. And say plainly that the old slide counted ten years of tickets.
- **Fix it at the source:** add fibre to the dropdown, and make "Other" require a note. Every
  cleaned spelling here is one Shazia's team doesn't have to make next year.
- **What breaks it:** a new product. The keyword list won't know it, and it'll fall to
  "Other" or the description. Watch the share of "Other": if it rises, something new is
  happening.
- **The number for Majid:** churn among customers who raised a fibre complaint, before and
  after whatever gets fixed. That's how he'll know this time.

## Write your own

The 11 checks test what we thought of. Shazia said things they don't. Add checks to
`exercise/evals/mine.json`: see `exercise/evals/scoring.py` for the format and
[`solution/mine.json`](solution/mine.json) for three examples.

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 12"**: Claude plays Majid and Shazia. You type
  anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 12"**: Claude runs the evals, reads your code and reviews it like a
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
