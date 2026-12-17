<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 19. Qanat Capital wants an AI that drafts investment memos, and five other things

*"Patient capital. Abu Dhabi, since 2009."*

Qanat Capital is a mid-market investment firm in Abu Dhabi. Every deal goes to the
investment committee with a memo, and analysts build the first draft by hand from the
data room. Sultan, the managing partner, wants an AI to draft it. Over one call he asks
"can it also..." five more times. Our account manager has already written a scope that
says yes to all of it.

Nothing here is code. You write one page and defend it.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 19 call     # interview the customer
python3 recipes.py 19 eval     # check your scope document
```

Then come back. Everything below gives the answers away.

## The people

- **Sultan, managing partner.** Founded the firm. Every idea sounds small to him because
  "it's all the same data".
- **Najwa, head of research.** Runs the analysts, owns the memo template, measures
  everything. Every "can it also" lands on her team.
- **Edward, head of compliance.** Says no for a living. Usually right.

## 1. The call

Sultan opens with the ask, then adds to it every other turn. The reasons to say no are
with Najwa and Edward, and they only answer what you ask.

| Ask | Who | What you learn |
|---|---|---|
| "What happens if this doesn't get built?" | Sultan | The real goal: bid faster. They lost a deal in March, ten-day deadline, three-week memo |
| "How long does a first draft take today?" | Najwa | 6 working days. She tracked the last 11 memos in a sheet |
| "Which parts of the memo come from the documents?" | Najwa | Overview, financials, market. The thesis and risks are the partners' own words |
| "What does the committee need to trust a number?" | Edward | A data room page reference. A memo was sent back over one unsourced EBITDA |
| "Where can data room documents go?" | Edward | Nowhere. NDA, Qanat's own cloud tenant, no outside services |
| "What happens to a letter before it goes to investors?" | Edward | LP letters are regulated. He approves each one line by line |
| "Who makes the investment decision, and how is it recorded?" | Edward | The committee, in the minutes. "No machine says buy" |
| "Who keeps the CRM up to date?" | Najwa | Nobody. Half the pipeline is stale |
| "Who would act on the news alerts?" | Najwa | Nobody. The portfolio team is two people and hasn't asked |
| "Does real estate use the same memo?" | Najwa | No: valuations, not financials, another data room provider |
| "Who owns this after we've gone?" | Sultan | Najwa |
| "Which deal do we try it on?" | Najwa | Project Murjan, data room opens 11 January |

> **Ask this out loud:** "Before I say yes or no to that, can I ask Najwa and Edward one
> question about it?"

That's the whole skill on this call. Sultan asks for LP letters, a buy or pass score,
morning news alerts, CRM updates and the real estate team's memos. Each sounds small. Each
has a reason it isn't, and the reason is always with someone other than Sultan. A no with
no reason gets "why not? It's the same data". A no with Edward's reason gets "fine, write it
down so I remember".

**What you now know:** the project is the first draft of three memo sections, sourced to
the page, inside Qanat's tenant, measured in working days. Everything else is a second
project with its own owner, or no project at all.

## 2. First access

```bash
python3 recipes.py 19 eval
```

```
Score: 5/20

Failures, grouped
   5  out_with_reason               S11, S12, S13, S14, S15
   3  in_scope                      S07, S08, S09
   2  success_number                S17, S18
   1  one_page                      S01
   1  sections                      S03
   1  constraints                   S10
   1  owner                         S19
   1  leftovers                     S20
```

The draft is 491 words with no Out of scope section. Its In list has the thesis, a buy or
pass score, LP letters, news alerts, the CRM, real estate, a chat interface, dashboards,
and "any other use cases the partners identify". It sources figures "where possible",
when Edward said every number. Its approach is "the best available AI
models through their APIs". Its success line is "significantly improve analyst
productivity". Its owner is "TBD. IT or the vendor".

**The order to fix them in isn't the order of the counts.** "Through their APIs" breaks
the NDA, and Edward would stop the project on that line alone. A buy or pass score in scope
takes a decision away from the committee. Those come before the five missing reasons, and
long before the word count.

**These checks are shallow, and that's on purpose.** They read for sections, length, and
whether the facts from the call are there. They can't tell whether Sultan would sign it.
A document can pass all twenty and still read like it was written to pass twenty checks.
The real grade is a review: see the end of this page.

## 3. The build

Four edits, each from the call. The scores are real runs.

**Fix 1: an Out of scope section, with reasons. 5/20 to 11/20.**

```markdown
## Out of scope, and why

- **LP quarterly letters.** Regulated communications. Edward approves each one line by line.
- **A buy or pass score.** The committee decides and the minutes record who decided.
- **Morning news alerts.** Nobody would act on them. The portfolio team is two people and hasn't asked.
- **Writing to the CRM.** Nobody owns it and half the pipeline in it is stale.
- **Real estate memos.** A different template, valuations instead of financials. A separate project.
```

Every reason is something Najwa or Edward said, not "later" or "phase 2". Sultan will ask
again. When he does, the answer is already written in words his own people used.

**Fix 2: a number, with today's value. 11/20 to 13/20.** Working days from a data room
opening to a first draft. Today: 6, from Najwa's sheet. Target: 2, on Project Murjan and the
two deals after it. "Productivity" goes. It isn't a number, and nobody can disagree with
it, which is the problem.

**Fix 3: what's in, where it runs, who owns it. 13/20 to 18/20.** The In list drops the
thesis and risks, drops the five extras (they're in Out of scope now), names the three
sections that come from documents, and puts a page reference next to every number, not
"where possible". "The best
available AI models through their APIs" becomes "inside Qanat's own cloud tenant; data
room documents are under NDA and stay there". The owner becomes Najwa.

**Fix 4: one page. 18/20 to 20/20.** Vision, Approach, Deliverables, Timeline and Risks
go. "Phase 2: further features, integrations, etc. (TBD)" goes. The page ends at 384
words with a short list of what we need from Qanat: data room access, Najwa's last 11
memos, an hour with Edward.

**Then the skim.**

```bash
python3 recipes.py 19 eval --skim     # Sultan reads 120 words and the headings
```

Sultan won't read to the bottom. `--skim` checks that the first 120 words say what's being
built, give the number (6 working days to 2), and warn him that some of his asks are out,
and that there are few enough headings to take in at a glance. The draft after fix 3
scored 2/4 here: its first 120 words were mostly the account manager's vision statement,
with no number in them, and it had ten headings. Ours opens with one line that says what, the number, and that five asks
wait.

The whole thing: [`solution/scope.md`](solution/scope.md).

## 4. The handover

The scope is the handover. Send it to Sultan, Najwa and Edward together, and ask each for one
thing:

- **Sultan:** sign the first paragraph. If he wants one of the five back, he trades
  something out for it.
- **Edward:** read the In list and say what he'd block. Better now than in week four.
- **Najwa:** confirm she'll keep measuring days to first draft in the same sheet, so
  February's number compares with today's.
- **Write down when each no gets revisited.** Real estate after the pilot works. The CRM
  once someone owns it. That's what makes a no stick: a date, not a refusal.

## Write your own

The checks test what we thought of. Write your own in `exercise/evals/mine.json`: the
format is at the top of [`exercise/evals/checks.py`](exercise/evals/checks.py). Good
ones to add: the thesis named in Out of scope with the reason, the pilot deal and its
date, Edward's hour before the pilot.

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 19"**: Claude plays Sultan, Najwa and Edward. You type
  anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 19"**: Claude runs the checks, reads your scope and reviews it like a
  senior FDE, without handing you the solution. For a written recipe, that review is the
  real grade.

## Practise this live

We run a discovery call like this one live, and you call the questions.

- **Free Lightning Lesson, Tue 22 Dec 2026, 17:00 UTC:** [Live FDE discovery call: find the facts the customer hides](https://maven.com/p/9c3679/live-fde-discovery-call-find-the-facts-the-customer-hides?utm_source=fde-recipes)
- **Free Lightning Lesson, Tue 5 Jan 2027, 17:00 UTC:** [Hiring FDEs and knowing what level they're at](https://maven.com/p/77fb3b/hiring-fd-es-and-knowing-what-level-they-re-at?utm_source=fde-recipes)
- **The course:** [FDE Practice: The Customer Half of the Job](https://maven.com/mfaz/fde-customer-half?utm_source=fde-recipes). A simulated customer you talk to freely, scope defended live, and a debrief with us.

---

[resourcefulengineer.com](https://resourcefulengineer.com/?utm_source=fde-recipes) ·
[guides](https://resourcefulengineer.com/guides/?utm_source=fde-recipes) ·
[field notes](https://resourcefulengineer.com/blog/?utm_source=fde-recipes)
