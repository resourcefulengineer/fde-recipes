<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 23. Bina Contracting wants an AI that just uses their data

*"We build what we promise."*

Bina Contracting builds towers, schools and villas across Riyadh. The CEO wants to ask an
AI "how are my projects doing" and get an answer. "We have fifteen years of data. Just use
our data." The data is three project lists: finance's ERP export, planning's schedule and
the site managers' tracker.

Before anything reads the data, you build the map: for each field the assistant would
show, which file is the truth, who keeps it right, and how often it changes. Then you
find where the three lists disagree.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 23 call     # interview the customer
python3 recipes.py 23 eval     # see the map fail, then fix it
```

Then come back. Everything below gives the answers away.

## The people

- **Abdulaziz, CEO.** Wants answers, not files. "Who owns the data? Everyone."
- **Gareth, commercial manager.** Owns contracts and variations in the ERP. Exact about
  money.
- **Munira, head of planning.** Keeps the master schedule. The only person who already
  reconciles the lists, by hand.
- **Mona** (finance controller) and **Waleed** (construction director) own parts of it
  too. You hear about them; you don't meet them.

## 1. The call

Abdulaziz opens with "just use our data". The data is three files, and the people who
understand them are Gareth and Munira.

| Ask | Who | What you learn |
|---|---|---|
| "How many live projects do you have?" | Abdulaziz | Depends who you ask. Three different counts in the last board pack |
| "What happens today when a project runs late?" | Abdulaziz | He hears it from the client first |
| "Which list decides what a live project is?" | Gareth | The ERP, status Active. The site sheet has tenders they haven't won |
| "What does Retention mean?" | Gareth | Finished. Waiting for the last 5%. Not live |
| "Who keeps the contract values right?" | Gareth | Him. Every variation goes through him |
| "Who owns invoicing, and when does it change?" | Gareth | Mona's team. Monthly, export on the 3rd |
| "Which percent complete is the real one?" | Munira | The consultant's certified figure, in her schedule, monthly. Site numbers run ahead |
| "Who fills in the site tracker?" | Munira | Waleed's site managers, every Thursday. Only place for manpower |
| "Are project codes written the same everywhere?" | Munira | No. Planning drops "BC-". Site engineers type anything |
| "How does a new contract reach your schedule?" | Munira | Late. Nobody tells her |

> **Ask this out loud:** "When two of these files disagree, whose number wins?"

Ask it per field. The answer is different for each, and it's never "IT".

Then Abdulaziz twice: forecast which projects will lose money, and connect the site
cameras. Both are traps. A forecast trained on data with three project counts and no
owners predicts nonsense with confidence. Cameras don't show certified progress, which is
what the client pays on.

**What you now know:** "just use our data" is the project. The AI is the easy part, after
someone decides whose number is the number.

## 2. First access

```bash
python3 recipes.py 23 eval
```

```
Score: 3/15

Failures, grouped
   3  conflicts                     O12, O13, O14
   1  owners_are_people             O03
   1  field_live_projects           O04
   1  field_contract_value          O05
   1  field_invoiced                O06
   1  field_pct_complete            O07
   1  field_forecast_finish         O08
   1  field_site_manager            O09
   1  field_manpower                O10
   1  live_list                     O11
```

The starter map was written by someone who only talked to IT. Owners are "IT", "Finance",
"Planning team" and "Site team". Everything refreshes in "real-time". The site tracker is the source
for live projects and percent complete, because it looks the most up to date. Here is one
project across the three files:

```
finance_erp.csv         BC-2202,Al Mursalat Mall,Retail REIT,Active,141000000,21451557,2026-12-03
planning_schedule.csv   2202,Al Mursalat Mall,2025-04-01,2026-11-28,2027-12-28,50,2026-11-25,Sami
site_tracker.csv        bc 2202,Al Mursalat Mall,Eng. Fahad,70%,363,2026-12-10
```

Three spellings of one code. 50% certified, 70% according to site. An assistant reading the
site tracker tells Abdulaziz the mall is 70% done. The client is paying for 50.

**The order to fix them in isn't the order of the counts.** Progress from the wrong file is
the worst: it's the number Abdulaziz will repeat to a client. Then the live list, because
it's the board pack again. Owners next. The joins last, though they look the most
technical.

## 3. The build

Three changes, each from the call. The scores are real runs.

**Fix 1: FIELDS, from what people said. 3/15 to 11/15.**
[`solution/build_map.py`](solution/build_map.py)

```python
"pct_complete":    {"source": "planning_schedule.csv", "owner": "Munira", "refresh": "monthly"},
"invoiced":        {"source": "finance_erp.csv", "owner": "Mona", "refresh": "monthly"},
"site_manager":    {"source": "site_tracker.csv", "owner": "Waleed", "refresh": "weekly"},
```

One person per field, each one named on the call. Nothing is "real-time": the ERP is
exported on the 3rd, certificates come monthly, the tracker on Thursdays. An assistant
that says "as of today" when it means "as of the 3rd" is wrong in a way nobody catches.

**Fix 2: live means Active. 11/15 to 12/15.** Seven retention and four closed projects drop
out of the ERP's 41. Thirty live projects. That's the count for the board pack, and the
map says which file it came from.

**Fix 3: one code, three spellings. 12/15 to 15/15.**

```python
m = re.fullmatch(r"\s*(?:bc[\s-]*)?(\d{4})\s*", raw, re.I)
return f"BC-{m.group(1)}" if m else None
```

Normalise every code to the ERP's form first, then compare. The three conflict lists
fall out: two site tracker rows that aren't projects (tenders TND-27 and TND-30), two live
contracts missing from planning (BC-2251, BC-2295), and six projects where site and
certified progress are more than 10 points apart. Each list is a job for a named person:
Gareth confirms the tenders, Munira adds the two contracts, Waleed's managers explain the
six.

**Then next quarter.**

```bash
python3 recipes.py 23 eval --nextquarter   # March's exports, same three files
```

New projects, new tenders, new disagreements. And the site managers now write tenders as
"Tender 11" instead of "TND-11". A map that filtered `startswith("TND-")` scores 15/15 now
and 14/15 in March. Ours rejects anything that isn't a four-digit BC number, which is what
Gareth actually said: if it isn't in the ERP, it isn't a project.

## 4. The handover

The map is the handover. Run `python3 exercise/ownership/build_map.py` and send
`ownership.json` to Abdulaziz, with one line on top: "30 live projects, from the ERP,
owner Gareth."

- **Each owner agrees to their line.** Gareth, Mona, Munira and Waleed each sign off on the
  fields with their name. A map nobody agreed to is a guess.
- **When it's re-run:** after the ERP export on the 3rd, every month.
- **Who chases the conflicts:** Munira already does it by hand. Make it official, and give
  her the three lists instead of a spreadsheet.
- **What the assistant may say:** only fields on the map, with the "as of" date of their
  source. Then build the assistant.

## Write your own

The checks test what we thought of. Add your own in `exercise/evals/mine.json`. Each is
one assertion on what `build_map()` returns:

```json
{"id": "M01", "key": "fields.pct_complete.source", "op": "!=", "value": "site_tracker.csv",
 "why": "Munira said site percentages run ahead of the certified figure."}
```

`key` is a dotted path into the result, `op` is one of `==`, `!=`, `<`, `>`, `in`, `has`.
Good ones: progress never from the site tracker, a known tender in the conflict list, the
ERP export not empty.

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 23"**: Claude plays Abdulaziz, Gareth and Munira. You
  type anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 23"**: Claude runs the evals, reads your map and reviews it like a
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
