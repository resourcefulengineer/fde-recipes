<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 14. Sakan Home wants 40,000 product pages in Arabic

*"Home, delivered. Sakan."*

Sakan Home sells furniture and home goods online across the Gulf. The Arabic site for
Saudi launches in six weeks, and the press release is out. They've paid a year up front
for a translation engine. The plan is to run forty thousand pages through it and press
publish. The engine is fine on most sentences. The pages it gets wrong are the ones that
cost money.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 14 call     # interview the customer
python3 recipes.py 14 eval     # see the pipeline fail, then fix it
```

Then come back. Everything below gives the answers away.

## The people

- **Callum, chief digital officer.** Promised all forty thousand pages on launch day. Bought
  the engine, then told content.
- **Hana, head of content.** Ran the pilot. Has a customer's screenshot she can't stop
  thinking about. One of the two people who can read the Arabic.
- **Yousef.** The other one. You never meet him.

## 1. The call

Callum opens with the ask. The facts are with Hana.

| Ask | Who | What you learn |
|---|---|---|
| "What happens if you do nothing?" | Callum | Arabic visitors convert at half the English rate, and Saudi is the biggest market |
| "Which words must never be translated?" | Hana | Brand names, in glossary.csv. Oasis is a brand and a word |
| "How should sizes appear in Arabic?" | Hana | Exactly as in English. The engine turned 220 by 95 into 95 by 220 |
| "How do product codes look on the Arabic site?" | Hana | SK-2240-B showed up as B-2240-RL on phones |
| "What went wrong in the pilot?" | Hana | Six percent came back in English, unchanged, and nobody noticed |
| "Who reviews the Arabic?" | Hana | Two people, sixty pages a day. The engine does two hundred |
| "Which pages matter most?" | Hana | The top five sellers in any batch |
| "Are some categories harder?" | Hana | Bedding and lighting. The pilot was all sofas |
| "Who runs this once we've gone?" | Callum | "Hana's team, or the agency." New pages arrive every week |

> **Ask this out loud:** "In the pilot, how did you find out a page was wrong? Who
> noticed, and how long after it went live?"

Then Callum cuts in twice. First: rewrite the English descriptions while you're at it. Then:
generate Arabic SEO keywords. Both are traps. Two people can read sixty pages a day, and
every new thing the pipeline writes is another thing they have to read. "After launch,
and here's why."

**What you now know:** this isn't a translation project. The engine is bought and paid
for. It's a quality project: protect what must not change, catch what the engine got
wrong, and spend two people's sixty pages a day where they matter.

## 2. First access

```bash
python3 recipes.py 14 eval
```

```
Score: 6/21

Failures, grouped
   4  brand_terms               G01, G02, G03, G04
   3  units                     U01, U02, U03
   3  rtl_codes                 B01, B02, B03
   3  held                      V01, V02, V03
   1  within_budget             R01
   1  held_reviewed             R04
```

The eval runs a batch of forty pages through your pipeline, scores the pages that carry a
check, then scores the review plan. Here is one page straight through the engine:

```
Size 220 x 95 x 80 cm. Free assembly.
المقاس 80 × 95 × 220 سم. مجاني التركيب.
```

Read right to left, that's 80 by 95 by 220: a sofa standing on its end. And
"Cloud Nine grey linen sofa" comes back as the Arabic for cloud and nine.

**The order to fix them in isn't the order of the counts.** Four brand failures look like
the biggest problem. A reversed size is worse: a customer orders a rug for the wrong room
and Sakan pays for the return, which is Hana's story. English published on the Arabic
site is next, because nobody notices. Brands, then the codes.

## 3. The build

Five changes, each from the call. The scores are real runs.

**Fix 1: check every page, hold what's wrong. 6/21 to 10/21.** [`solution/pipeline.py`](solution/pipeline.py)

After translation, look for English that shouldn't be there. If there is any, the page is
`hold`, with the reason. The engine never says it wasn't sure; this is the only way to
know. Plain pages must still publish: holding everything passes nothing. R04 passes
too: no page goes live with English in it before someone has read it.

**Fix 2: protect sizes and codes before translating. 10/21 to 13/21.**

```python
text = CODE.sub(lambda m: tag(m.group()), text)
for rx in (DIMS, RANGE, QTY):
    text = rx.sub(lambda m: tag(m.group()), text)
```

The engine leaves anything in `{{ }}` alone. Swap sizes, ranges and codes for tags, then
put the originals back. Fixing reversed numbers after the fact would be guessing.

**Fix 3: brands from the glossary. 13/21 to 17/21.**

Same trick, with the terms from `glossary.csv`, never typed into the code. Any case except
all lower: "Oasis" and "OASIS" are the brand, "an oasis of calm" is a word.

**Fix 4: isolate codes and sizes. 17/21 to 20/21.**

```python
LRI, PDI = "\u2066", "\u2069"
kept.append(LRI + value + PDI)
```

A left-to-right isolate keeps SK-2240-B reading left to right inside Arabic text. It's
invisible, and it's the difference between Hana's screenshot and a working page.

**Fix 5: a review plan two people can do. 20/21 to 21/21.**

Held pages first, then the top five sellers, then one random page per category, seeded so
the same batch gives the same plan. Capped at what Hana and Yousef can read. The category
spot checks are there because the pilot was all sofas.

**Then tomorrow's batch.**

```bash
python3 recipes.py 14 eval --nextbatch
```

New brands from the glossary (one in capitals), "sea glass" as a material next to the
Sea Glass brand, millimetres, metres, watts, a range with a unit, and new words the engine
doesn't know. A pipeline without isolates scores 15/18 here; one with brands typed into
the code fails all four brand pages. Ours passes 18/18.

## 4. The handover

New pages arrive every week, and Callum's answer was "Hana's team, or the agency". Make it
one name.

- **Owner:** Hana owns the glossary. A new supplier brand goes in before its pages run,
  or they'll be translated. One line in a CSV, no deploy.
- **How you know it's broken:** the held rate. It ran under ten percent on our batches. If
  it doubles, the engine changed or a new category arrived.
- **Every day:** the held pages and why, and the plan for Hana and Yousef. Sixty pages,
  the ones that matter.
- **Tell Callum:** not "all forty thousand on launch day". The top sellers correct on
  launch day, the rest as they pass review. Measure Arabic conversion against English,
  from half.
- **Tell the engine vendor:** the reversed sizes. Every customer of theirs selling
  furniture in Arabic has the same bug.

## Write your own

The pages test what we thought of. Some things from the call they don't: "oasis" as a word
on a page that also has the Oasis brand, a supplier brand in a description rather than a
title, a code and a size in one sentence. Add pages to `exercise/evals/mine.json`, each
with a `case` and a `check`; the check names are at the
top of `exercise/evals/checks.py`, and [writing evals](../../guides/writing-evals.md) has
the habit.

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 14"**: Claude plays Callum and Hana. You type
  anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 14"**: Claude runs the evals, reads your code and reviews it like a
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
