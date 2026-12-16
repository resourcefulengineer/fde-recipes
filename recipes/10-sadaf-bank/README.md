<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 10. Sadaf Bank wants its complaints classified for the regulator

*"Banking that listens."*

Sadaf Bank reports every customer complaint to the central bank twice a year, by category.
This year the regulator changed the categories, the licensed model kept classifying, and the
half-year return came back rejected. The head of compliance wants it automated, and right.

The bank and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 10 call     # interview the customer
python3 recipes.py 10 eval     # see the classifier fail, then fix it
```

Then come back. Everything below gives the answers away.

## The people

- **Rachel, head of compliance.** Signs the return. Has had one rejected and doesn't intend
  to have a second.
- **Karim, complaints team lead.** Reads every complaint the model isn't sure of, which is
  fewer than it should be. Knows exactly what the mapping got wrong.

## 1. The call

Rachel has the regulator. Karim has the complaints.

| Ask | Who | What you learn |
|---|---|---|
| "What happens if you do nothing?" | Rachel | The return came back for fraud filed under cards. A second rejection is a formal finding |
| "When did the categories change, and which apply to which complaints?" | Rachel | From 1 July. H1 resubmitted in the old five, H2 in the new seven |
| "Is it the date received or the date closed?" | Rachel | Received. The CRM's date column is the closed date |
| "When is the return due?" | Rachel | 31 January, both halves |
| "How are fraud complaints categorised now?" | Karim | FRAUD is new. IT's mapping still files it as cards or accounts |
| "What about complaints about the app?" | Karim | DIGITAL is new. The mapping still sends it to SERVICE |
| "What language are the complaints written in?" | Karim | One in twelve is Arabic. The model calls all of them SERVICE |
| "Who owns this after we've gone?" | Rachel | Karim's team labels and answers for it. Rachel signs |

> **Ask this out loud:** "Why exactly did the regulator send it back?"

A rejection letter is the best requirements document you will ever get. It says which
category was wrong and why, in the regulator's words. Ask for it before you open the model.

Then Rachel asks for two more things. First: predict which complaints will escalate to the
regulator. Then: draft the replies to customers, in both languages. Both are traps.
Escalation prediction is a new model with no labels yet, and drafted replies put the bank's
words in front of customers, which needs its own review. Neither gets the return accepted.
"Not before 31 January, and here's why."

**What you now know:** the model isn't the problem. It does what it was trained to do, on
categories that no longer exist. The problem is everything around it: which scheme, which
date, a mapping that can't split one category into two, and a language it can't read.

## 2. First access

```bash
python3 recipes.py 10 eval
```

Each category is scored the way the regulator reads the return: precision and recall, both
85% or more, one category at a time.

```
Score: 4/14

Failures, grouped
   1  old: LOANS                H1-3
   1  old: CHARGES              H1-4
   1  old: SERVICE              H1-5
   1  new: ACCOUNTS             H2-1
   1  new: CARDS                H2-2
   1  new: FRAUD                H2-3
   1  new: SERVICE              H2-6
   1  new: DIGITAL              H2-7
   1  received_date             EDGE
   1  arabic                    ARAB
```

Here's why the return came back, in the eval's own words:

```
H2-3  new: FRAUD     FAIL  precision 0%, recall 0%: 24 of 50 filed as CARDS, 20 as ACCOUNTS
H2-6  new: SERVICE   FAIL  precision 40%, recall 100%: 38 of 99 were really DIGITAL, 6 FRAUD
```

Not one fraud complaint was reported as fraud. The mapping is one old category to one new
category, so it cannot produce a category that didn't exist before. No amount of model
tuning fixes that: the model never sees the new categories.

**Fix the order by harm.** Fraud first: it's what the regulator rejected, and a second
rejection is a finding. Then the scheme by date, because a complaint in the wrong half is
wrong in two returns at once. Then DIGITAL and Arabic.

## 3. The build

Four changes, each from the call. The scores are real runs.

**Fix 1: fraud is its own category. 4/14 to 7/14.**

Work out the new category first, from the text, because it's the finer one. Fraud and scams
go to FRAUD before anything else looks at them, because fraud complaints mention cards:

```python
FRAUD = (r"did ?n.?o?t make|never made|not (me|mine)\b|unauthori[sz]ed|scam|fraud|phishing|..."
```

For H1 complaints, fold it back the way the circular says: card fraud was CARDS, scam
transfers were ACCOUNTS.

**Fix 2: the date received. 7/14 to 9/14.** `complaint["received"]`, not `["closed"]`.
Twenty-four complaints came in the last ten days of June and closed in July. They belong to
H1, in the old categories, and the starter put them in H2 in the new ones. Wrong in both
returns.

**Fix 3: DIGITAL. 9/14 to 10/14.** App, online banking, login and password complaints go to
DIGITAL in H2, and stay SERVICE in H1. SERVICE still fails in both halves. Look at why:

```
H1-5  old: SERVICE   FAIL  precision 81%, recall 100%: 8 of 104 were really CARDS, 8 CHARGES
H2-6  new: SERVICE   FAIL  precision 71%, recall 100%: 5 of 56 were really CARDS, 4 FEES
```

**Fix 4: read Arabic. 14/14.** The vendor model answers SERVICE, 91% confident, to every
Arabic complaint. That's what was left inside SERVICE. A small set of Arabic keywords per
category (`بطاق` for cards, `رسوم|عمولة` for fees) is enough here. In production, this is
where you'd ask the vendor for a model that reads Arabic, and in the meantime route Arabic
complaints to Karim's team.

**Then next quarter.**

```bash
python3 recipes.py 10 eval --nextquarter
```

January to March 2027, all new scheme, written differently: "not mine", "claiming to be from
the bank", "internet banking", a phishing email that also mentions a login, and a quarter of
it in Arabic. If those fail after the 14 pass, you fixed sentences, not categories.

The whole thing: [`solution/classify.py`](solution/classify.py).

## 4. The handover

- **Owner:** Karim. His team labels the complaints and answers the regulator's questions
  about them, so the rules live where he can read them: one list per category, in both
  languages.
- **The check before every return:** run the eval on a sample Karim's team labelled by hand,
  per category. If any category drops under 85%, it doesn't go to Rachel yet.
- **Tell IT:** the mapping table can't represent a split. Next time the regulator changes the
  categories, the mapping is the first thing to throw away, not the last.
- **Tell the vendor:** the model can't read Arabic and says SERVICE at 91% confidence. That
  confidence number means nothing for Arabic text.
- **The number for Rachel:** returns accepted first time. It was zero for zero this year.

## Write your own

The 14 checks score what we thought of. Karim said things they don't. Add checks to
`exercise/evals/mine.json`: see `exercise/evals/scoring.py` for the format and
[`solution/mine.json`](solution/mine.json) for three examples.

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 10"**: Claude plays Rachel and Karim. You type
  anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 10"**: Claude runs the evals, reads your code and reviews it like a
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
