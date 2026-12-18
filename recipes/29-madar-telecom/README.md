<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 29. Madar Telecom wants someone to maintain the tool

*"Always in range. Madar."*

Madar Telecom in Kuwait has a SIM reconciliation script that finds SIMs active on the
network but never billed. Ibrahim wrote it and left in 2023. Your team has kept it alive,
your engagement is ending, and the head of revenue assurance wants you to keep maintaining
it under a support contract. The script is 350 lines long.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 29 call     # interview the customer
python3 recipes.py 29 eval     # see the tool fail, then shrink it
```

Then come back. Everything below gives the answers away.

## The people

- **Fahad, head of revenue assurance.** Likes the money the script finds. Would happily
  pay someone else to worry about it.
- **Muna, revenue assurance analyst.** Runs it every month. Not a developer, and a little
  scared of it.
- **Laura, information security.** Found the script on a shared drive during an audit.
- **Ibrahim.** You never meet him. You meet his code.

## 1. The call

Fahad opens with the ask. Muna knows how it's really used, and Laura knows what's wrong
with it.

| Ask | Who | What you learn |
|---|---|---|
| "Who would own it if we didn't maintain it?" | Fahad | Muna. An analyst, not a developer |
| "What does it find? What's it worth?" | Fahad | KWD 41,000 a year in unbilled SIMs last quarter |
| "Which options do you actually use?" | Muna | The plain report. FTP, Excel, email, tickets, forecast: unused since 2023 |
| "Who uses the report, and how?" | Muna | Finance's macro, by column position. One byte moves, month-end breaks |
| "Where do you run it?" | Muna | Her Windows laptop. Python 3.9, can't install anything |
| "How often, and when?" | Muna | First working day of every month |
| "Does it ignore any SIMs?" | Muna | Anything activated in the last 48 hours. The 48 is in "at least two places" |
| "Have the input files ever broken it?" | Muna | Excel adds an invisible character at the start, and blank lines |
| "Anything in the script that worries security?" | Laura | A ticketing token and an email password, on a shared drive |
| "What happens to those credentials now?" | Laura | They get rotated after you leave, whatever you do |

> **Ask this out loud:** "Muna, could you run it now, from scratch, while I watch and
> don't touch anything?"

Then Fahad asks twice for more. First: a web dashboard so the CFO can watch leaks live.
Then: port it to the new Spark platform. Both are traps. The problem is that nobody at
Madar can run a 350-line script; a dashboard and a Spark port make it bigger and need a
developer to keep alive. The right answer is "not as part of handing it over, and here's
why".

**What you now know:** the support contract is the wrong fix. The right one is a tool
small enough for Muna to own, producing exactly the report finance already reads.

## 2. First access

```bash
python3 recipes.py 29 eval
```

```
Score: 5/13

Failures, grouped
   1  short enough to own           CODE
   1  dead options gone             CODE
   1  no secrets in the code        CODE
   1  runs on Muna's laptop         CODE
   1  settings in one place         CODE
   1  how to run it                 README
   1  who owns it                   README
   1  what not to change            README
```

The four passing checks that matter are the four `same report as today` rows: your copy
and the one in production (`exercise/customer/production/simrecon.py`) run on four
months of exports, and the reports must be identical, byte for byte. Right now they are,
because you haven't changed anything. The job is to keep those four green while
everything else changes. That's the whole discipline of simplifying someone else's code:
behaviour first, then size.

**The order to fix them in isn't the order of the counts.** The secret is one check, and
it's the one with a clock on it: the script is on a shared drive. But it lives in dead code,
so deleting the dead code removes it. Start there.

## 3. The build

Four changes, each from the call. The scores are real runs.

**Fix 1: delete what nobody uses. 5/13 to 7/13.**

FTP upload, Excel export, email, tickets, the churn forecast, the v1 loader, the unused
config class, and the imports that came with them. Muna said none of it has run since
2023. Both secrets lived in that code, so they go with it. Deleting them from the file
doesn't un-share three years of a shared drive; that's why Laura rotates them anyway.

**Fix 2: settings in one place, nothing in Ibrahim's home folder. 7/13 to 9/13.**

`/home/ibrahim/recon` goes. `--billing`, `--network` and `--date` become required, so Muna
always says which exports and which month. The 48-hour lag was written twice, once as
`LAG_HOURS` and once as a bare `48` inside `too_new()`. Now it's once, with the reason next
to it.

**Fix 3: merge the duplicates. 9/13 to 10/13.**

Two number normalisers that were the same code, two loaders that were the same code, two
rule functions that could be one. 350 lines become about 90. The four reports stay
identical.

**Fix 4: a README in Muna's words. 10/13 to 13/13.**

The exact command, when to run it, who owns it, and the warning that matters most:
finance's macro reads the report by column position, so don't change it. See
[`solution/README.md`](solution/README.md).

**Then the edge.**

```bash
python3 recipes.py 29 eval --edge
```

Three months of messier exports: a byte-order mark from Excel, blank lines, spaces around
values, numbers with dashes or `00965`, lowercase statuses, duplicate rows. The old script
quietly handled all of them. A rewrite that opens files as plain `utf-8` and doesn't strip
values passes all 13 checks today and fails all three `--edge` reports. Every "simplify
this" job has a few of these: a line that looks like noise and is really a fix for an
incident nobody wrote down. Muna told you about one of them. The production copy and
`--edge` find the rest.

The whole thing: [`solution/simrecon.py`](solution/simrecon.py).

## 4. The handover

The point was never a smaller script. It was Muna owning it:

- **Owner:** Muna, by name, with Fahad as backup. Not a support contract.
- **Rehearse it:** Muna runs it from the README on last month's exports while you watch
  without touching the keyboard. The report must match production's.
- **Switch over:** run both versions side by side for one month-end. If the reports match,
  retire the old one.
- **Security:** Laura rotates the old token and password. Tell her they're gone from the
  code and why that isn't enough.
- **The number to watch:** the KWD found each quarter. If it drops to zero, suspect the
  exports before celebrating.
- **The extras:** the dashboard and the Spark port are written down as Fahad's next
  requests, each with what it would need, starting with a developer to own it.

## Write your own

The checks test what we thought of. Write small cases for what they don't: a SIM activated
exactly 48 hours before the report date, a number with eight digits and a leading zero, a
billing row with no plan. Add them to `exercise/tool/mine.json`; both versions run on them
and must agree. The format is at the top of `exercise/checks/checks.py`, and there are
three examples in `solution/mine.json`. See also [writing evals](../../guides/writing-evals.md).

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 29"**: Claude plays Fahad, Muna and Laura. You type
  anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 29"**: Claude runs the evals, reads your code and reviews it like a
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
