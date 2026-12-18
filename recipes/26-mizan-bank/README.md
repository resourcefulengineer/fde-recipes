<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 26. Mizan Bank wants another document parser

*"Banking, in balance. Mizan."*

Mizan Bank in Manama wants a parser for salary certificates. Every personal loan needs one,
and the lending team types them in by hand. The head of lending has engineers ready and
wants you to get them moving. It's a reasonable ask. Whether a parser is the right thing
to build is what the call is for.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 26 call     # interview the customer
python3 recipes.py 26 eval     # see the draft fail, then rewrite it
```

Then come back. Everything below gives the answers away.

## The people

- **Jassim, head of retail lending.** Wants his own tool, by the back-to-school loan campaign.
- **Anjali, lending engineering lead.** Knows who in the bank has built what, and what it
  cost them. Won't say it unless asked.
- **Andrew, lending operations manager.** Six people keying certificates. Knows the volumes
  to the minute.
- **Yousef, head of platform.** You never meet him. He said no once before, and you'll find
  out why.

## 1. The call

Jassim opens with the ask. The facts are with Anjali, and she only answers what you ask.

| Ask | Who | What you learn |
|---|---|---|
| "Has anyone else in the bank built a parser like this?" | Anjali | Four teams: Trade Finance, KYC Operations, Cards, SME Banking. Lending would be fifth |
| "What OCR do they use, and what does it cost?" | Anjali | The same one, Qalam, on four licences. BHD 18,000 a year each |
| "How much work is it to keep one running?" | Anjali | Three engineer-days a month per team, fixing templates |
| "What do they have in common?" | Anjali | Document in, fields out with a confidence score, unsure ones to a person |
| "What's different between them?" | Anjali | The documents and fields. KYC keeps images ten years, the rest five |
| "Has anyone asked Platform before?" | Anjali | Trade Finance, in 2024. Yousef said no: nobody said who owns the schemas or who pays |
| "When does Platform plan its work?" | Anjali | By quarter. The Q2 roadmap closes on 15 January |
| "How many, and how long does each take?" | Andrew | 2,300 a month, eleven minutes each by hand |
| "What could lending put in if Platform built it?" | Jassim | Two engineers for a quarter |
| "Why now?" | Jassim | The back-to-school loan campaign, end of Q3 |

> **Ask this out loud:** "Before we build anything: has anyone else in the bank already
> solved this, and what happened to it?"

Then Jassim asks twice for more. First: can the parser score the applicant, a quick credit
model? Then: an upload screen in the mobile app. Both are traps. A credit model is a model
risk and governance project of its own, the upload screen belongs to another team, and
both make the request to Platform bigger and easier to refuse. The right answer is "not in
this request, and here's why".

**What you now know:** the useful thing to build is a document, not a parser. A request
that gets Platform to build one service for five teams, written so it answers the
questions that sank the last one.

## 2. First access

```bash
python3 recipes.py 26 eval
```

```
Score: 5/16

Failures, grouped
   1  names every team              sme
   1  the common need               common
   1  what differs                  differs
   1  licence cost                  cost
   1  upkeep cost                   cost
   1  a concrete ask                ask
   1  a date that matters           ask
   1  what lending puts in          ask
   1  no fifth parser               plan
   1  no blame                      tone
   1  one page                      all
```

The starter is Anjali's team's project plan. It's not a bad plan, for a parser:

```
We will build our own parser in Python with Tesseract for OCR, so we don't pay for another
licence. Trade Finance built something similar for letters of credit; we can look at their
code. Cards did salary slips too, but theirs is in Java.

We can't wait for Platform. They are too slow and they turned Trade Finance down anyway.
```

It knows the other parsers exist and treats them as code to copy. It names the platform
team only to blame it. And it's written to the wrong reader: lending's own engineers, not
the person who can make the problem go away for everyone.

**The order to fix them in isn't the order of the counts.** "No fifth parser" is one check,
and it's the one that matters: a request that still plans a fifth copy gets ignored however
good the rest is. Then the ask, because a request without one is a complaint. Count is not
severity.

## 3. The build

Four changes, each from the call. The scores are real runs.

**Fix 1: delete the plan. 5/16 to 4/16.**

The "How we'll build it" section goes, Tesseract and blame with it. The score drops,
because the only place the draft named Trade Finance, Cards and KYC was as code to copy.
That's a useful thing to notice: the draft knew about the other teams and still didn't
think to ask them anything.

**Fix 2: who needs it. 4/16 to 8/16.**

All five teams, each with the document it parses, and lending's own numbers: 2,300
certificates a month, eleven minutes each by hand. Five teams is what makes it a platform.
One team asking is what Yousef turned down in 2024.

**Fix 3: what's common, what differs, what five copies cost. 8/16 to 12/16.**

```
- Licences: each parser has its own Qalam licence, BHD 18,000 a year. Four cost BHD
  72,000 today. A fifth makes it BHD 90,000 for the same OCR, five times.
- Upkeep: each team spends about three engineer-days a month fixing templates when a
  layout changes. Five teams is fifteen engineer-days a month, 180 a year, on the same fix.
```

What differs matters as much as what's common. KYC keeps images ten years and the rest
five, and every team's fields are its own. Saying so up front is how you show Platform you
know a shared service isn't one size fits all.

**Fix 4: the ask, first. 12/16 to 16/16.**

A shared extraction service on the Q2 roadmap, before 15 January. Lending as first
customer, with two engineers for a quarter working inside Platform. It goes at the top: the
reader should know what you want before they know why.

**Then Yousef.**

```bash
python3 recipes.py 26 eval --yousef
```

Two more checks: the questions that sank the 2024 request. A version of our request
without the "Who pays" section and the line on schemas scores 16/16 and 16/18 under
`--yousef`. The fix is two short paragraphs: each team owns its own document schemas,
Platform owns the service; one Qalam licence held by Platform, with the team licences
retired as each team moves over. If you didn't ask Anjali about 2024, you'd never know
those were the questions.

The whole thing: [`solution/request.md`](solution/request.md).

**What the checks can't tell you.** They look for sections, names, numbers and phrases.
They can't tell whether Yousef would say yes, or whether the Cards lead would sign it.
That's a review: say "Review my recipe 26" in Claude Code.

## 4. The handover

You're not building anything here, so the handover is the request landing with the right
people:

- **Sent to:** Yousef, with the Trade Finance, KYC, Cards and SME leads copied. Ask each of
  them, before it goes, whether they'd move over. Their yes is the evidence.
- **Owner on lending's side:** Anjali, by name, for the two engineers and the first
  document type.
- **The date that matters:** 15 January, the Q2 roadmap. Put it in Jassim's calendar.
- **If Platform says no:** lending keeps keying by hand one more quarter. Not a fifth parser.
  Agree that with Jassim now, before he hears no.
- **The number to watch:** 2,300 certificates at eleven minutes is about 420 hours a month
  of Andrew's team. That's the before. Write it down.

## Write your own

The checks test what we thought of. The call has more: four in ten certificates are in
Arabic, the back-to-school deadline, the extras you said no to. Add checks to
`exercise/checks/mine.json`; the format is at the top of `exercise/checks/checks.py`, and
there are three examples in `solution/mine.json`. See also [writing evals](../../guides/writing-evals.md).

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 26"**: Claude plays Jassim, Anjali and Andrew. You
  type anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 26"**: Claude runs the evals, reads your request and reviews it like a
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
