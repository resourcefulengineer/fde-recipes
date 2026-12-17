<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 20. Sahil Permits Authority wants the demo shipped for permit season

*"One permit, one window."*

Sahil Permits Authority issues marine and coastal permits. Officers check every
application by hand against a paper checklist, forty minutes each. We demoed a tool that
does the checklist in seconds, the minister's office loved it, and now the director wants
it shipped for the season. The demo ran on our cloud, our sign-in and a model API in the
United States. Nobody has asked yet where production runs.

Nothing here is code. You write the plan that gets the demo from our world into theirs.

The authority and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 20 call     # interview the customer
python3 recipes.py 20 eval     # check your plan
```

Then come back. Everything below gives the answers away.

## The people

- **Amal, director of digital services.** The minister's office calls her weekly. Thinks
  the hard part is done because the demo worked.
- **Farhan, head of infrastructure and security.** Has already read the demo's traffic in
  his firewall logs. Every answer is a rule.
- **Wafa, head of the permits section.** Runs the six officers. Wants to know what
  happens to her counter when it breaks.

## 1. The call

Amal opens with "can you ship what you showed us?" The answer is with Farhan, and it's no,
not as it is.

| Ask | Who | What you learn |
|---|---|---|
| "When does this need to be live, and why then?" | Amal | 1 March, when the permit season opens |
| "What did you see the demo connect to?" | Farhan | Four things: our login, a US model API, a Frankfurt bucket, an error monitoring service |
| "Where does production have to run?" | Farhan | Sahab GovCloud only. No outbound internet. None |
| "What data has to stay in the country?" | Farhan | Names, national ID numbers, documents. Logs and backups too |
| "How do staff sign in?" | Farhan | Hawiya, SAML only, roles from Hawiya groups. No local accounts |
| "Where can a model run, and which ones?" | Farhan | Sahab's GPU tenancy, approved list only. A new model takes a quarter |
| "What has to happen before production?" | Farhan | A six-week security assessment, starting when he has the plan |
| "When can you change production?" | Farhan | Thursday nights, 22:00 to 02:00. Rollbacks too |
| "If it goes wrong on a Sunday morning, what do your officers do?" | Wafa | Back to the paper checklist on the current portal, same shift. She decides |
| "Who runs this once it's live?" | Amal | Farhan's team, through the Sahab service desk |

> **Ask this out loud:** "Farhan, what did you see our demo connect to?"

He's already looked. Customers with a security team often have, and they're waiting to
see whether you ask. Then read our own stack sheet, `exercise/demo/stack.md`. His
firewall caught four outside calls. The sheet has ten parts, and six more problems
he didn't mention: the database, emails to applicants via Ireland, an OCR API, a font
CDN, an analytics snippet, and 40 real applications with national ID numbers still in
our Frankfurt bucket.

Then Amal twice: can it answer applicants on the public website, and can it check title
deeds against the land registry? Both are traps. A public chatbot is a second security
assessment. The land registry is another entity's system and needs a data-sharing
agreement. Neither fits before 1 March.

**What you now know:** "ship the demo" means rebuilding where it runs, how people sign in
and where the model lives, then six weeks of assessment, inside a date that doesn't move.

## 2. First access

```bash
python3 recipes.py 20 eval
```

```
Score: 7/23

Failures, grouped
   4  dependencies                  P07, P08, P09, P10
   3  residency                     P11, P12, P13
   3  dates                         P18, P19, P20
   2  identity                      P14, P15
   2  model                         P16, P17
   2  rollback                      P22, P23
```

The draft has all the right headings and almost nothing under them that survives the
call. "No changes are needed to its dependencies." "All data is encrypted, so location
doesn't matter." "Keep using the hosted API for now. The data we send is anonymised."
Officer accounts in our admin console. Go live in week 2. Rollback: "redeploy the previous
version", of a system going live for the first time.

**The order to fix them in isn't the order of the counts.** National ID numbers going to a
US model API is the one that ends the project, and "anonymised" won't survive Farhan's
first question. Data residency and dependencies first. Dates last: they fall out of
everything else.

**These checks are shallow, and that's on purpose.** They read for sections, dates, and
whether the facts from the call are there. They can't tell whether Farhan would start his
assessment on this plan. The real grade is a review: see the end of this page.

## 3. The build

Five sections, each from the call. The scores are real runs.

**Fix 1: every dependency, and where it goes. 7/23 to 12/23.**

```markdown
| Part | Demo | Production |
|---|---|---|
| Sign-in | our identity provider, local accounts | Hawiya over SAML, see Identity |
| Model | external API, United States | an approved model on Sahab's GPU tenancy |
| Uploaded files | bucket, Frankfurt | Sahab object storage, in-country |
| Error tracking | hosted service, United States | self-hosted on Sahab, request bodies scrubbed |
```

Plus a residency section that names what Farhan named: national ID numbers, documents,
logs and backups. Error tracking matters more than it looks. Every exception the demo
threw went to the US with the request attached, and the request had the application in
it. Dropping the old summary also dropped the only mention of 1 March, so one check fails
until the dates go back in.

**Fix 2: Hawiya, not our accounts. 12/23 to 14/23.** SAML 2.0, roles from the
`permit-officer` and `permit-supervisor` groups, no local passwords. Someone who leaves
the authority loses access when Hawiya removes them. With local accounts, nobody would
remove them.

**Fix 3: the model moves. 14/23 to 17/23.** Onto Sahab's GPU tenancy, and a model
already on the council's approved list. A new one takes a quarter, which misses the season.
Switching models changes the answers, so we re-run the demo's 40 applications on it and
show Wafa the difference. "For now" and "anonymised" go.

**Fix 4: dates, not weeks. 17/23 to 21/23.** Plan to Farhan on Thursday 7 January, which
starts his six weeks. Assessment ends Thursday 18 February. Production deploy that night,
in the window. A week of officers running it next to paper. Go or no-go on Thursday 25
February. Season opens Monday 1 March. No slack, so the plan says so: if the assessment
slips, go-live slips.

**Fix 5: a rollback that works. 21/23 to 23/23.** Wafa decides. Trigger: a wrong
checklist on a real application, or the tool down for 30 minutes. Officers go back to the
paper checklist on the current portal within the same shift. The portal stays live all
season, which is what makes rollback cheap.

**Then the rest of the stack.**

```bash
python3 recipes.py 20 eval --scan     # the parts of the demo nobody said out loud
```

`--scan` checks the six things only `exercise/demo/stack.md` mentions: the database, the
email service in Ireland, the OCR API, the font CDN, the analytics snippet, and the 40
real applications still in our bucket. A plan that moves only the four things Farhan saw
scores 23/23 on the main checks and 0/6 here. That's the lesson: the customer tells you
what they saw. Your own setup has the rest, and you wrote it.

The whole thing: [`solution/plan.md`](solution/plan.md).

## 4. The handover

The plan goes to Farhan first, because his six weeks start when he has it.

- **Owner:** Farhan's operations team, through the Sahab service desk, from 1 March.
- **How they know it's broken:** officers report wrong checklists to Wafa, and the
  service desk sees errors in the self-hosted tracker. Not in ours.
- **What to do:** Wafa moves officers back to paper. Fixes go out in the next Thursday
  window.
- **Switch it off:** the current portal never goes away this season. Switching off is
  telling officers to use it.
- **Our cloud:** a date when it holds nothing of Sahil's, and Farhan gets it in writing.

## Write your own

The checks test what we thought of. Write your own in `exercise/evals/mine.json`: the
format is at the top of [`exercise/evals/checks.py`](exercise/evals/checks.py). Good
ones to add: what happens if the assessment slips, re-running the demo applications on
the approved model, who runs it after go-live.

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 20"**: Claude plays Amal, Farhan and Wafa. You
  type anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 20"**: Claude runs the checks, reads your plan and reviews it like a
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
