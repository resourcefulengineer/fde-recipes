<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer: learn the half of FDE work that isn't code" width="100%">
</a>

# FDE recipes

**Practise the customer half of forward deployed engineering.** 30 fictional engagements
that run on your laptop. Interview the customer, find what would sink the project, then fix
it until the checks pass.

No API key. No install. Python 3.9+.

## Start here

```bash
git clone https://github.com/resourcefulengineer/fde-recipes
cd fde-recipes
python3 recipes.py 01 call
```

You're now on a call with Bukra Building Services. Ask questions. Type `/done` when finished,
and you'll see which facts you found and which you missed.

Then:

```bash
python3 recipes.py 01 eval
```

Their agent scores 6/20. Fix it. Every failure traces back to something said on the call.

## How every recipe works

| Step | Command | What happens |
|---|---|---|
| 1. The call | `python3 recipes.py NN call` | Interview the customer. They only answer what you ask |
| 2. The work | edit the files in `exercise/` | Fix their agent, script or document |
| 3. The checks | `python3 recipes.py NN eval` | See what passes. Some recipes add harder modes, like `--peak` |
| 4. The answer | the recipe's README | Our worked example: the call, each fix with its real score, the handover |

Stuck? `python3 recipes.py NN eval --solution` runs ours. `python3 recipes.py list` shows every recipe.

## Practise with Claude

Open [Claude Code](https://claude.com/claude-code) in this folder and say:

- **"Start the customer call for recipe 07"**: Claude plays the customer. Ask anything.
- **"Review my recipe 07"**: Claude runs the checks and reviews your work like a senior FDE.

## The recipes

### Part 1. Find the real problem

They ask for one thing. The call tells you what they need.

| # | The ask | What you build |
|---|---|---|
| 01 | [Bukra Building Services wants a WhatsApp bot before summer](recipes/01-bukra-building-services/) | a support agent with tools and evals |
| 02 | [Rimal Rent-a-Car wants AI to check return photos for damage](recipes/02-rimal-rent-a-car/) | photo triage with a person in the loop |
| 03 | [Nakhla Schools wants an admissions FAQ assistant](recipes/03-nakhla-schools/) | a policy Q&A agent that cites, asks and refuses |
| 04 | [Nahr Power & Water wants AI to cut call handling time](recipes/04-nahr-power-and-water/) | a handling-time baseline from the call log, before any AI |
| 05 | [Sumac Kitchens wants sentiment analysis on its reviews](recipes/05-sumac-kitchens/) | no-show flags for weekend shifts, from rotas and attendance |
| 06 | [Qimma Talent wants AI to rank CVs](recipes/06-qimma-talent/) | a CV ranking a recruiter signs off, with an audit trail |

### Part 2. Inside their systems

Their data and systems are where it goes wrong.

| # | The ask | What you build |
|---|---|---|
| 07 | [Marsa Freight wants AI to read its customs documents](recipes/07-marsa-freight/) | field extraction from scanned Arabic declarations, with a review queue |
| 08 | [The Ministry of Coasts and Ports wants AI to draft its tender answers](recipes/08-coasts-ministry/) | a fully local search and drafting assistant that respects clearance and cites sources |
| 09 | [Hilal Markets wants a Ramadan demand forecast](recipes/09-hilal-markets/) | a Ramadan forecast that lines up on the lunar calendar and corrects for empty shelves |
| 10 | [Sadaf Bank wants its complaints classified for the regulator](recipes/10-sadaf-bank/) | a complaint classifier scored per category, with the right category scheme for each date |
| 11 | [Rafa Clinics wants appointment reminders by WhatsApp](recipes/11-rafa-clinics/) | a reminder pipeline with consent, recycled-number, guardian and privacy checks |
| 12 | [Sila Connect wants to know what its customers complain about](recipes/12-sila-connect/) | category clean-up and a top-issues count you can put in front of a board |

### Part 3. Build to the constraints

The build is easy. Their rules make it hard.

| # | The ask | What you build |
|---|---|---|
| 13 | [Layali Hotels wants a concierge that books the spa](recipes/13-layali-hotels/) | a booking tool that can't double-book |
| 14 | [Sakan Home wants 40,000 product pages in Arabic](recipes/14-sakan-home/) | batch translation with a glossary and spot checks |
| 15 | [Qalam & Rowe wants a clause finder across every contract](recipes/15-qalam-rowe/) | search that respects ethical walls, in snippets, counts and empty results too |
| 16 | [Falak Ground Services wants shift handovers written for them](recipes/16-falak-ground-services/) | handover summaries that know what to forget |
| 17 | [Mafatih Properties wants leads routed by language](recipes/17-mafatih-properties/) | language detection and routing, scored per language |
| 18 | [Wadi Bank wants every call summarised for quality checks](recipes/18-wadi-bank/) | speech-to-text plus summary, with redaction, consent and evals |

### Part 4. Scope and pushback

Saying no well, and writing down what success means.

| # | The ask | What you build |
|---|---|---|
| 19 | [Qanat Capital wants an AI that drafts investment memos, and five other things](recipes/19-qanat-capital/) | a one-page scope document, defended |
| 20 | [Sahil Permits Authority wants the demo shipped for permit season](recipes/20-sahil-permits-authority/) | a migration and identity plan |
| 21 | [Dukkan Fresh wants staff made to use the shelf-gap tool](recipes/21-dukkan-fresh/) | a feedback prompt for the tool, and an analysis of where staff drop off |
| 22 | [Majlis Media wants the recommender project finished, for a new boss](recipes/22-majlis-media/) | a note re-agreeing the success number |
| 23 | [Bina Contracting wants an AI that just uses their data](recipes/23-bina-contracting/) | a data ownership map: every field's source of truth, owner and refresh, and where the project lists disagree |
| 24 | [Sanad Insurance wants its policy assistant live, and legal wants every answer explained](recipes/24-sanad-insurance/) | citations, refusals and an audit log for a policy-question assistant |

### Part 5. Hand over and prove it

What you leave behind is the work.

| # | The ask | What you build |
|---|---|---|
| 25 | [Rahma General Hospital wants the reminder system handed over](recipes/25-rahma-general-hospital/) | a runbook a stranger can follow at 3am |
| 26 | [Mizan Bank wants another document parser](recipes/26-mizan-bank/) | a product request to the platform team, instead of a fifth parser |
| 27 | [Qafila Logistics wants the renewal signed](recipes/27-qafila-logistics/) | the savings number finance will sign, from before and after ops data |
| 28 | [Barq Power & Water wants a proof of value](recipes/28-barq-power-and-water/) | a working slice by week three: one question, one team, their real data |
| 29 | [Madar Telecom wants someone to maintain the tool](recipes/29-madar-telecom/) | a smaller, simpler tool that someone else can run, with the same output |
| 30 | [Yours: write up a real engagement](recipes/30-yours/) | a recipe from your own work |

New to this? `python3 recipes.py warmup` is a two-minute question menu with a clock.

## Why this exists

Most FDE material teaches the build: RAG, agents, evals. Projects rarely die there. They die
because nobody asked how tenants find their job without a number, which fields must never reach
a customer, or who keeps it running after you leave. These recipes practise asking.

The [guides](guides/) cover the habits behind them:
[the five questions](guides/five-questions.md),
[designing from the call](guides/design-from-the-call.md),
[writing evals](guides/writing-evals.md) and
[how a recipe is built](guides/recipe-format.md).

## Practise this live

- **Free Lightning Lesson, Tue 22 Dec 2026, 17:00 UTC:** [Live FDE discovery call: find the facts the customer hides](https://maven.com/p/9c3679/live-fde-discovery-call-find-the-facts-the-customer-hides?utm_source=fde-recipes)
- **Free Lightning Lesson, Tue 5 Jan 2027, 17:00 UTC:** [Hiring FDEs and knowing what level they're at](https://maven.com/p/77fb3b/hiring-fd-es-and-knowing-what-level-they-re-at?utm_source=fde-recipes)
- **The course:** [FDE Practice: The Customer Half of the Job](https://maven.com/mfaz/fde-customer-half?utm_source=fde-recipes). A simulated customer you talk to freely, a scope defended live, and a debrief with us.

17:00 UTC is 20:00 in Riyadh, 21:00 in Dubai and 12:00 in New York.

## Who we are

[The Resourceful Engineer](https://resourcefulengineer.com/?utm_source=fde-recipes) is
**Faz** (Mohammed Fazalullah Qudrath), who leads cloud and AI architecture at CNTXT in Riyadh
after close to six years at AWS, and **Nikhil** (Nikhil Kapila), who connects AI agents to
building hardware on live sites at Luxtron Systems in Dubai and co-organises AI Tinkerers Dubai.

Every company and person in these recipes is fictional.

---

[resourcefulengineer.com](https://resourcefulengineer.com/?utm_source=fde-recipes) ·
[guides](https://resourcefulengineer.com/guides/?utm_source=fde-recipes) ·
[field notes](https://resourcefulengineer.com/blog/?utm_source=fde-recipes) ·
[fde-skills](https://github.com/resourcefulengineer/fde-skills)
