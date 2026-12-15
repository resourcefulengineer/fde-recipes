<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 07. Marsa Freight wants AI to read its customs documents

*"From the quay to your door."*

Marsa Freight clears about three hundred import shipments a week through Dammam and Jeddah.
Every shipment has a Saudi customs declaration, scanned, and three clerks type each one into
the clearance system by hand. The managing director wants AI reading them. A contractor built
an extractor that read every demo scan perfectly. The contractor picked the demo scans.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 07 call     # interview the customer
python3 recipes.py 07 eval     # see the extractor fail, then fix it
```

Then come back. Everything below gives the answers away.

## The people

- **Ghanim, managing director.** Wants it before Q1, when volume doubles. Pays the fines.
- **Huda, customs clearance supervisor.** Has seen every kind of scan there is. Her team
  re-keys the bad ones today. Answers exactly what you ask.

## 1. The call

Ghanim has the ask. Huda has the scans.

| Ask | Who | What you learn |
|---|---|---|
| "What happens if you do nothing?" | Ghanim | Q1 doubles the volume. Last year's temporary clerks keyed half of it wrong |
| "What does a wrong declaration cost you?" | Ghanim | A fine, and SAR 600 a day while the container waits. Keying by hand is six minutes. Slow beats wrong |
| "What language are the declarations in?" | Huda | Half are Arabic only. Not one English label |
| "How are the amounts written?" | Huda | Often in Arabic digits, with Arabic thousands and decimal marks |
| "Which calendar are the dates in?" | Huda | Often Hijri, sometimes with the Gregorian date too. The system needs Gregorian, and there's a month table in the ERP |
| "How do the dates come out of the OCR?" | Huda | Back to front, year first. Always day before month |
| "How is the currency written?" | Huda | As a word: ريال سعودي, دولار أمريكي, درهم. Rarely a code |
| "Which scans can't you trust?" | Huda | Phone photos. Under 0.8 confidence, a `?` in a field, or a missing line: a person re-keys it |
| "What if both dates are on it and they don't match?" | Huda | It was amended. A person checks it |
| "Is there anything you always check yourself?" | Huda | Anything over a million riyals, in any currency |
| "Who works the review queue?" | Ghanim | Huda's team, and Huda owns the rules |

> **Ask this out loud:** "What does a wrong one cost you, compared to a slow one?"

That one answer decides the whole design. Ghanim says slow beats wrong. So the job isn't
"read every document". It's "read the ones you're sure of, and hand the rest to Huda's team
with a reason".

Then Ghanim comes back twice. First: can it check the HS code is right for the goods? Then:
WhatsApp the customer when their declaration clears. Both are traps. The first is a
classification problem with its own data and its own liability, and the second is a
messaging project. Neither helps a clerk key three hundred declarations. "Not for Q1, and
here's why."

**What you now know:** this isn't an OCR project. The OCR already works. It's a project about
Arabic, two calendars and two digit sets, and about knowing when not to trust yourself.

## 2. First access

```bash
python3 recipes.py 07 eval
```

```
Score: 6/19

Failures, grouped
   2  arabic_digits             D07, D08
   2  arabic_only               D09, D19
   2  hijri_date                D10, D11
   2  rtl_date                  D12, D13
   2  low_confidence            D15, D16
   1  currency_words            D14
   1  date_conflict             D17
   1  high_value                D18
```

The six that pass are the six that look like the demo. Here is D10, from the OCR:

```
رقم البيان / Declaration No: 4471023310
التاريخ / Date: 27/05/1447 هـ
التاريخ الميلادي / Gregorian date: 18/11/2025
البند الجمركي / HS Code: 0804.10.00
القيمة / Value: 73,500.00 SAR
```

The extractor reads `27/05/1447` as day, month, year and files the declaration on 27 May
1447. No error, no warning. That's the failure to fear: not a crash, a confident wrong
answer going straight to customs.

**Fix the order by harm, not count.** D15 to D18 are documents a person must see: a blurry
photo, an amended declaration, a 1.45 million riyal shipment. They're going into the system
unchecked. That's Ghanim's fine. Everything else is a document that should have been read
and wasn't, which costs a clerk six minutes.

## 3. The build

Four changes, each from the call. The scores are real runs.

**Fix 1: a review queue. 6/19 to 9/19.**

Send a document to a person when the OCR confidence is under 0.8, when any field is missing
or has a `?` in it, or when the value is over a million riyals (dollars at 3.75). Three
fixed. And look at what the failures turned into: D07, D09 and the rest went from "went in
wrong" to "clean document sent to a person". That's the right direction. A document the
reader can't handle now costs six minutes instead of a fine.

Three still go in wrong: D10 and D11, the Hijri dates, and D17, an amended declaration with
a Hijri date. `1447-05-27` is a valid date, so no rule fires. The queue catches what the reader knows it doesn't know. It can't catch what it's sure
of and wrong about.

**Fix 2: read Arabic. 9/19 to 13/19.**

```python
DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹\u066c\u066b", "01234567890123456789,.")
```

Normalise every digit before matching anything, and match labels in either language
(`رقم البيان|declaration no`). The Arabic-only scans and the Arabic-digit scans go through.

**Fix 3: dates. 13/19 to 18/19.**

```python
if parts[0] > 31:
    y, m, d = parts        # the OCR read it right to left
else:
    d, m, y = parts        # never month first on these
if 1300 < y < 1600 or "هـ" in s:
    start = HIJRI.get(f"{y}-{m:02d}")
```

A four-digit number first means the year came first. A year between 1300 and 1600 is Hijri,
converted with the ERP's month table, not a formula. When a scan has both dates and they
disagree, it goes to a person: Huda says that's an amended declaration, and half the time the
Hijri date is the right one.

The table matters. The Hijri calendar Saudi Arabia uses is set by an authority, and a
formula can be a day out. Marsa's table is what their clerks use, so it's what the reader
uses. In production, get the table from whoever the customer trusts for it, and ask how it's
updated.

**Fix 4: currency as words. 19/19.** `ريال|ر\.س` is SAR, `دولار` is USD, `درهم` is AED.

**Then next week's scans.**

```bash
python3 recipes.py 07 eval --nextbatch
```

Ten scans from Jeddah you haven't seen: Persian-style digits (`۴۴۷۱` rather than `٤٤٧١`),
Hijri dates with dashes, `م` after a Gregorian date, a 310,000 dollar shipment that is over a
million riyals, and a scan with the HS code line missing entirely. If those fail after the 19
pass, you fixed documents, not behaviour.

The whole thing: [`solution/extract.py`](solution/extract.py).

## 4. The handover

- **Owner:** Huda. Her team works the review queue and she owns the rules: the confidence
  floor, the million-riyal line. Put them where she can change them without a developer.
- **The number to watch:** how many documents go to review each week. If it creeps up, the
  scans changed (a new port, a new form), not the clerks.
- **The number that matters to Ghanim:** wrong declarations that reached customs. It should be
  zero. Count them from the fines, not from the reader's opinion of itself.
- **What it never does:** guess. Every document it isn't sure of goes to a person with a
  reason: "dates disagree", "unreadable character in hs_code".
- **The Hijri table:** it runs out at the end of 1448. Someone on Huda's team adds the next
  year, and until they do, every date past the table goes to review.

## Write your own

The 19 cases test what we thought of. Huda said things they don't test. Add cases to
`exercise/evals/mine.json`, with the OCR text inline: see `exercise/evals/checks.py` for the
format and [`solution/mine.json`](solution/mine.json) for three examples.

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 07"**: Claude plays Ghanim and Huda. You type
  anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 07"**: Claude runs the evals, reads your code and reviews it like a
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
