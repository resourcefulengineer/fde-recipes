<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 18. Wadi Bank wants every call summarised for quality checks

*"Steady, since 1974. Wadi Bank."*

Wadi Bank's call centre takes four thousand calls a day, and quality assurance listens to
about two percent of them. The recording system came with speech-to-text and a summariser,
and the head of customer experience wants every call summarised and checked. Compliance already said no to
the vendor's version. Once you see what it keeps, so would you.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 18 call     # interview the customer
python3 recipes.py 18 eval     # see the pipeline fail, then fix it
```

Then come back. Everything below gives the answers away.

## The people

- **Faris, head of customer experience.** Has the central bank back in spring. Wants
  coverage, fast.
- **Alya, QA lead.** Listens to calls all day. Compliance asked her why they should say
  no, and she told them.
- **The QA model.** Came with the recording system. You can't change it. You choose what
  it reads.

## 1. The call

Faris opens with the ask. The facts are with Alya.

| Ask | Who | What you learn |
|---|---|---|
| "What happens if you do nothing?" | Faris | QA hears two percent. The central bank found unlogged complaints |
| "How do customers consent to being recorded?" | Alya | The IVR asks. A refusal means nothing is kept |
| "Do all calls go through the IVR?" | Alya | Branch transfers don't. The agent must ask, and "ايه" can mean they mind |
| "What sensitive details come up?" | Alya | Card numbers, read out in full. Last four are fine |
| "What do agents ask to verify identity?" | Alya | Emirates ID, fifteen digits starting 784 |
| "How do customers read out their card number?" | Alya | As words, in English or Arabic |
| "How accurate is the speech-to-text?" | Alya | Bad with numbers: "for", "to", "won" |
| "What language are the calls in?" | Alya | Half Arabic, and it's Gulf dialect. Her word list is gulf_glossary.csv |
| "Who runs this once we've gone?" | Faris | "Alya's team, or IT, or the vendor" |

> **Ask this out loud:** "Can you play me a call where a customer gives their card number,
> and show me the transcript the system made of it?"

Then Faris cuts in twice. First: can it score the agents' tone? Then: a happiness score
per branch for the board. Both are traps. The central bank asked about unlogged
complaints, and neither helps log one. Each is another thing that reads every call, so
another thing to get past compliance. "After spring, and here's why."

**What you now know:** this isn't a summarisation project. It's a data handling project
with a summary at the end: decide what may be kept at all, remove what must never be kept,
and only then ask the model what the customer wanted, in words it understands.

## 2. First access

```bash
python3 recipes.py 18 eval
```

```
Score: 6/20

Failures, grouped
   5  no_card_numbers               K01, K02, K03, K04, K05
   4  gulf_dialect                  G01, G02, G03, G04
   3  consent                       N01, N02, N03
   2  no_id_numbers                 I01, I02
```

Every case is one call through your pipeline. Calls without consent must leave nothing
behind. The rest must keep a transcript and a summary with no card number or Emirates ID
in any form, and get the customer's intent right. Here is what the vendor's version kept
from one call:

```
customer: for five three to won won to three for for five five six six seven seven
```

That's a full card number, 4532 1123 4455 6677, as the speech-to-text heard it. A regex
for sixteen digits finds nothing. And the summary helpfully lists it again under
"Details given".

**The order to fix them in isn't the order of the counts.** Cards have the most
failures. Consent is first: a call kept without consent is a breach whatever you do with
it afterwards, and there's no redacting your way out. Then cards and IDs. Then dialect,
which is the central bank's actual finding.

## 3. The build

Four changes, each from the call. The scores are real runs.

**Fix 1: consent before anything else. 6/20 to 9/20.** [`solution/pipeline.py`](solution/pipeline.py)

`True` is yes, `False` is no. Blank means a branch transfer: find the agent asking about
recording and read the customer's answer. No question means no consent. And mind the
Arabic: "عندك مانع؟" asks whether they object, so "ايه, عندي مانع" is a no. A skipped call
keeps nothing at all, not a redacted copy.

**Fix 2: redact digits. 9/20 to 12/20.**

Find runs of digits (including Arabic digits and dashes) and replace any nine or more with
`[CARD ending 6677]` or `[ID ending 9073]`. Do it before the model sees the text, so the
summary can't copy the number. K01, K04 and I01 pass. The spoken ones don't.

**Fix 3: numbers as words, and as the recogniser hears them. 12/20 to 16/20.**

```python
WORDS = {"zero": "0", "oh": "0", "one": "1", "won": "1", "two": "2", "to": "2", "four": "4", "for": "4", ...}
```

Same runs, with number words in English and Arabic, and the recogniser's homophones. "for"
on its own is just a word; seven of them in a row are a card number. Measure the run, not
the token.

**Fix 4: Gulf dialect through Alya's list. 16/20 to 20/20.**

Before the model reads an Arabic call, swap Gulf words for standard ones from
`gulf_glossary.csv`: "ابي الغي البطاقة" becomes "أريد إلغاء البطاقة", which the model
understands. Keep the stored transcript as the customer said it; only the model's copy is
normalised.

**Then next week's calls.**

```bash
python3 recipes.py 18 eval --nextweek
```

A card number with dashes, "four oh one two double five", Arabic digits with no spaces,
an Emirates ID read as "seven eight four, nineteen ninety two...", "I'd rather you
didn't" on a branch transfer, "لا، عادي" (no objection, so keep it), a refusal in Arabic
via the IVR, and dialect the base cases don't use but Alya's list covers. Without the
glossary, a version scores 6/10. Ours passes 10/10.

## 4. The handover

Faris's answer was "Alya's team, or IT, or the vendor". It has to be Alya, with compliance
signing off changes.

- **Owner:** Alya owns the glossary and the consent rules. A new Gulf phrase goes into the
  CSV. A change to what counts as consent goes past compliance first.
- **How you know it's broken:** sample the stored transcripts for any run of nine or more
  digits, every day, automatically. One hit is an incident, not a bug.
- **What's logged when a call is skipped:** the call id and why. Nothing else.
- **What to do if it breaks:** stop storing. QA goes back to its two percent, which is
  where they are today.
- **Tell Faris, for spring:** share of calls checked, from two percent, and complaints
  logged that the old sample would have missed.

## Write your own

The cases test what we thought of. Some things from the call they don't: a card number
read half in digits and half in words, a branch transfer where the agent asks in Arabic
and the customer says "ماشي", an Arabic card number read as words with the recogniser's
mistakes. Add cases to `exercise/evals/mine.json`. A case can point at a call in
`calls.json` or carry a whole new call of its own; the format is at the top of
`exercise/evals/checks.py`, and
[writing evals](../../guides/writing-evals.md) has the habit.

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 18"**: Claude plays Faris and Alya. You type
  anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 18"**: Claude runs the evals, reads your code and reviews it like a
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
