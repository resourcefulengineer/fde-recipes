<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 22. Majlis Media wants the recommender project finished, for a new boss

*"The Gulf, told straight."*

Majlis Media is a news publisher in Doha. We're halfway through building a "related reads"
recommender for its articles. The head of digital who signed the charter left in October.
The new chief digital officer, Shaikha, started in November. She wants the project
finished by its end date.

Nothing here is code. You write a short note that re-agrees what success means, before
the team spends ten more weeks building.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 22 call     # interview the customer
python3 recipes.py 22 eval     # check your note
```

Then come back. Everything below gives the answers away.

## The people

- **Shaikha, chief digital officer.** Six weeks in. Came from a subscription business.
  Inherited the project.
- **Varun, data engineer.** On the project since the start. Knows the charter, the
  dashboards, and what's left.
- **Hannah, managing editor.** Runs the newsroom. Protects its rules and its editors.
- **Majed**, the old head of digital. Signed the charter, left in October. You never meet
  him.

## 1. The call

Shaikha opens with "where are we?" The honest answer is "building toward your
predecessor's number", and nobody has said so out loud.

| Ask | Who | What you learn |
|---|---|---|
| "Who signed off this project, and are they still here?" | Varun | Majed. He left. Nobody has re-agreed anything |
| "What was the success metric in the charter?" | Varun | Pages per visit, 1.6 to 2.2 |
| "What number do you need this to move?" | Shaikha | Trial sign-ups from article pages. Page views don't pay |
| "What's the sign-up rate from article pages today?" | Varun | 0.9 per 1,000 article views, last eight weeks |
| "Can you tell which article a sign-up came from?" | Varun | No. The button isn't tagged. Two weeks of tracking first |
| "What's left in the plan?" | Varun | Half of it is a video carousel, built for page views |
| "Which readers should see premium recommendations?" | Shaikha | Those with three or more free articles this month |
| "Does the end date or budget change?" | Shaikha | No. 26 February, same budget |
| "Are there stories that must never carry a sign-up prompt?" | Hannah | Breaking news and public safety. Ever |
| "Who else has done work for this?" | Hannah | The video desk cut thirty clips for the carousel |
| "What do your editors worry this will do?" | Hannah | Machines rewriting headlines for clicks |
| "Who owns the number once we've gone?" | Shaikha | Varun |

> **Ask this out loud:** "The charter says pages per visit. Is that still the number you
> want us to move?"

It's an awkward question to ask a new boss about her predecessor's project. It's the only
one that matters. Without it, you deliver Majed's number to Shaikha in February.

Then Shaikha twice: can it write the headlines too, A/B tested? And can it go in the
podcast app? Both are traps. AI headlines are exactly what Hannah's editors are afraid of.
The podcast app has no sign-up flow to measure against her new number. And the end date
hasn't moved.

**What you now know:** the project still makes sense, pointed somewhere else. Different
number, different plan, same end date. The note's job is to make that explicit and get a
yes.

## 2. First access

```bash
python3 recipes.py 22 eval
```

```
Score: 4/17

Failures, grouped
   4  the_number                    R07, R08, R09, R10
   3  plan_changes                  R11, R12, R13
   2  sections                      R03, R04
   1  sponsor                       R06
   1  dropped                       R14
   1  decision                      R16
   1  leftovers                     R17
```

Our project manager's draft opens "To: Majed" and "we're on track to deliver the +40%
pages per visit". Next steps: the video carousel, an author rail, AI headline tests. "We'll
also track subscriptions too, as a secondary KPI, if time allows." It asks for sign-off on
carousel designs.

**The order to fix them in isn't the order of the counts.** A note to someone who has left,
promising a number the new sponsor doesn't want, is the whole problem. The number comes
first. The plan changes follow from it.

**These checks are shallow, and that's on purpose.** They read for sections, names and
numbers. They can't tell whether Shaikha would reply "yes" or whether the newsroom would
feel steamrolled. The real grade is a review: see the end of this page.

## 3. The build

Three sections, each from the call. The scores are real runs.

**Fix 1: the right person, the right number. 4/17 to 9/17.**

```markdown
- **Old:** pages per visit, from 1.6 to 2.2 in the charter. We stop reporting it.
- **New:** trial sign-ups per 1,000 article views.
- **Today:** 0.9, the average of the last eight weeks, from the subscriptions dashboard.
- **Target:** 1.5 by 26 February. Varun owns the number and reports it every Sunday.
```

Addressed to Shaikha, copied to Varun and Hannah, and the "good news, we're on track"
opening goes with Majed's name. The old number is named and retired, not
left running beside the new one. Two targets means the team keeps building for the old one.

**Fix 2: what changes. 9/17 to 14/17.** Tracking first: two weeks to tag the subscribe
button, because until then 0.9 can't be traced to any article and no target means
anything. Premium recommendations for readers with three or more free articles this
month. No sign-up prompts on breaking news or public safety, ever. The end date stays.
"Subscriptions as a secondary KPI, if time allows" goes: they're the number now.

**Fix 3: what goes, and the ask. 14/17 to 17/17.** The video carousel goes: it was built
for page views and it's half the remaining work. The author rail goes for the same reason.
AI headline tests go. Then one ask: Shaikha, a yes or a change, by Thursday 7 January.
Until then the team does the tracking work, which is needed either way. The page ends at
274 words.

**Then it gets forwarded.**

```bash
python3 recipes.py 22 eval --forwarded     # Shaikha sends it to the newsroom
```

Sponsors forward notes. This one goes to Hannah's editors and to the video desk, some of
whom worked for Majed. `--forwarded` checks there's no dashboard language (CTR, KPI, north
star, funnel), nothing that blames Majed, a line telling the video desk what happens to
their thirty clips, and a plain statement that headlines aren't touched. The draft after
fix 2 scored 2/4 here. The clips and the headlines are what the newsroom will read first.

The whole thing: [`solution/note.md`](solution/note.md).

## 4. The handover

The note is the record. When a sponsor changes once, it can change again.

- **Owner of the number:** Varun, weekly, from the same dashboard as today's 0.9.
- **What was agreed:** this note and Shaikha's reply, kept with the project charter.
  The charter alone is now wrong.
- **What to watch:** sign-ups attributed to articles after the tracking lands. If the
  number can't be measured by mid-January, say so before building anything else.
- **The newsroom:** Hannah hears about any change to where prompts appear before it ships.

## Write your own

The checks test what we thought of. Write your own in `exercise/evals/mine.json`: the
format is at the top of [`exercise/evals/checks.py`](exercise/evals/checks.py). Good
ones to add: who reports the number, the period behind today's value, what the team does
while it waits for Shaikha's answer.

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 22"**: Claude plays Shaikha, Varun and Hannah. You
  type anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 22"**: Claude runs the checks, reads your note and reviews it like a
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
