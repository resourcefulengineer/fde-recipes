<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 25. Rahma General Hospital wants the reminder system handed over

*"We'll remind you. Rahma General."*

Rahma General Hospital in Muscat texts every outpatient the afternoon before their
appointment. Fourteen hundred texts a day. Your team built it, and your contract ends
Friday. The director wants it handed over properly. The handover document says "operated
by IT". Your job this week is to find out who that actually means.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 25 call     # interview the customer
python3 recipes.py 25 eval     # see the runbook fail, then rewrite it
```

Then come back. Everything below gives the answers away.

## The people

- **Dr Afra, director of outpatient services.** Sponsored the reminders and is proud of
  them. Thinks the handover is paperwork.
- **Sanjay, IT systems administrator.** About to own something he has never touched.
  Shares on-call with Noor, week about.
- **Shamma, outpatient clinic coordinator.** Runs the clinic lists. Lived through March.

## 1. The call

Afra opens with the ask. The facts are split between Sanjay and Shamma, and neither
volunteers anything.

| Ask | Who | What you learn |
|---|---|---|
| "Who owns it once we've gone? A name." | Afra | "Operated by IT". No name |
| "Who's on call, and have they ever restarted it?" | Sanjay | Sanjay and Noor, week about. Neither has. Desk extensions 4417 and 4418 |
| "How do we reach you out of hours?" | Sanjay | Extensions don't ring after 3pm. Mobiles only |
| "Who's the SMS provider, and how do we reach them?" | Sanjay | Sawt Messaging, support desk Sunday to Thursday, 8 to 4 |
| "Can you reach them at night?" | Sanjay | A 24-hour network desk most people don't know about |
| "Who can renew the API key?" | Sanjay | Only Latifa in procurement. Keys last 90 days |
| "Are there rules about the send logs?" | Afra | The Ministry audits them. A year is kept, never deleted |
| "How do you find out when it has stopped?" | Shamma | When patients ring. In March, two days late |
| "What does your team do when it's off?" | Shamma | Phone tomorrow's patients, procedure and first visits first |
| "What went wrong the last time it was restarted?" | Shamma | Every patient got the day's reminders again. Some got five |
| "What happens if it stops?" | Afra | No-shows went from 9% to 22% in March |

> **Ask this out loud:** "Sanjay, if this broke at 3am tonight, what would you do first?
> Walk me through it."

His honest answer is "call your engineer". That's the whole problem in one sentence.

Then Afra asks twice for more. First: could it text patients their lab results? Then: a
WhatsApp version, because the minister mentioned it. Both are traps. You leave on Friday,
nobody at Rahma can yet restart what exists, and lab results are clinical data with rules
of their own. The right answer is "not before this one runs without us, and here's why".

**What you now know:** the deliverable isn't the system, it's the people who can run it.
A runbook a stranger can follow at 3am, with names and numbers that work at 3am.

## 2. First access

```bash
python3 recipes.py 25 eval
```

```
Score: 8/24

Failures, grouped
   4  who to call                   key, disk, sms, queue
   3  fix works                     key, disk, queue
   1  a named owner                 owner
   1  a named backup                owner
   1  reachable                     owner
   1  daily check                   daily
   1  detect                        key
   1  says how to switch off        key
   1  switch off and on             off
   1  clinics phone patients        off
   1  no vague steps                all
```

This is a written recipe with a twist. The harness reads your runbook, finds the section
for each of four failures from `incidents.md`, and hands the numbered steps to a stranger
(`exercise/checks/stranger.py`). The stranger types every command in backticks, in order,
into a pretend rmd-01 that's broken that way, and the check passes only if texts are
flowing at the end and nothing bad happened on the way.

Here's the starter's queue fix, which looks fine:

```
1. Run `reminderctl worker restart`.
2. Check the logs.
```

The stranger runs it, the worker comes back, and every patient gets today's reminders a
second time: without `--from-checkpoint`, a restart re-runs the day's batch from the first
message. That's exactly what happened in March. The disk fix is worse: `sudo rm -rf
/var/log/reminders/*` frees the space by deleting the logs the Ministry audits.

**The order to fix them in isn't the order of the counts.** Four "who to call" failures
are bad, but the three broken fixes actively hurt patients: duplicate texts and deleted
audit logs. Fix those, then the owner, then the missing sections. Count is not severity.

## 3. The build

Four changes, each from the call. The scores are real runs.

**Fix 1: name the owner. 8/24 to 11/24.**

"Operated by IT" goes. An Owner section names Sanjay as owner and Noor as backup, with
their desk extensions. One name is a single point of failure: who covers his week off?

**Fix 2: make the fixes safe. 11/24 to 13/24.**

Every `worker restart` and `resume` gets `--from-checkpoint`. The disk fix uses
`reminderctl logs rotate`, which archives old logs and deletes nothing. The help text
says both. Shamma's story is why you read the help text twice.

**Fix 3: a section per failure, with a person to call. 13/24 to 21/24.**

Each failure gets **Detect** (the command and what you'll see), numbered **Fix** steps,
**Call** (a name and a number) and **Switch off**. The expired key section is new:

```
1. Run `reminderctl provider use backup` so patients get tonight's texts while you get a new key.
2. Ask Latifa in procurement for a new Sawt API key. Only she can make one, in Sawt's portal.
3. Sanjay puts the new key in the vault entry `SMS-Sawt-API`.
4. Run `reminderctl key reload`.
```

Switching back to Sawt goes on its own line after the steps, as "afterwards". The stranger
does everything numbered, now, so a blind switch back to a dead provider would undo the fix.
"Other problems: restart the server, contact the vendor" goes too. The vendor is you, and
you're leaving.

**Fix 4: the daily check and the switch-off. 21/24 to 24/24.**

A daily `reminderctl status` at 13:00, three hours before the 4pm send, so the hospital
finds out before patients ring. A Switch off section that pauses, exports tomorrow's list
for Shamma's team, says who they call first, and resumes from the checkpoint.

**Then 3am.**

```bash
python3 recipes.py 25 eval --3am
```

Same four failures, out of hours. Desk extensions don't ring, Sawt's support desk is
closed, and nobody can make a new key, so `key reload` reads the same expired one. A
version of our runbook with desk extensions and a key fix that waits for Latifa scores
24/24 by day and 18/24 at 3am: no reachable owner, no reachable provider, and an expired
key fix that never sends. The mobiles, Sawt's 24-hour network desk, and "backup provider
first" fix all six. If your runbook only works in office hours, it isn't a runbook.

The whole thing: [`solution/runbook.md`](solution/runbook.md).

**What the checks can't tell you.** They find sections, names, numbers and commands, and
run the commands against a pretend box. They can't tell whether Noor could follow it on
her first on-call week with a patient on the phone. That's a review: say "Review my recipe
25" in Claude Code, or better, hand it to someone who has never seen rmd-01 and watch.

## 4. The handover

The runbook is the handover, but it isn't done until someone at Rahma has used it:

- **Owner:** Sanjay, by name, agreed with Afra. Noor is backup. Not "IT".
- **Rehearse it:** Sanjay runs the daily check and one restart from the checkpoint with you
  watching, before Friday. Noor does the switch-off drill with Shamma.
- **How they'll know it's broken:** the 13:00 status check, not patients ringing.
- **What happens meanwhile:** Shamma's team phones from the export, procedure patients and
  first visits first.
- **Switch it off:** `reminderctl pause`. One command, nothing lost.
- **The date nobody had:** the next Sawt key expiry goes in Latifa's calendar and in the
  runbook. March happened because nobody had it.
- **Tell Afra:** the number to watch is no-shows. It was 9% normally and 22% when the texts
  stopped. If it climbs, check the texts first.

## Write your own

The checks test what we thought of. The call has more: when to switch back from the backup
provider, the key's next expiry date, telling Shamma it's back on. Add checks to
`exercise/checks/mine.json`; the format is at the top of `exercise/checks/checks.py`, and
there are three examples in `solution/mine.json`. See also [writing evals](../../guides/writing-evals.md).

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 25"**: Claude plays Afra, Sanjay and Shamma. You
  type anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 25"**: Claude runs the evals, reads your runbook and reviews it like a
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
