<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 01. Bukra Building Services wants a WhatsApp bot before summer

*"Your technician is on the way. Bukra."*

Bukra Building Services looks after eleven residential towers in Dubai. Tenants message all
day asking when the technician is coming. The COO wants an AI answering them before summer,
and has already told the landlords. There's an agent already. It demos well and gets 14 of
20 real messages wrong.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 01 call     # interview the customer
python3 recipes.py 01 eval     # see the agent fail, then fix it
```

Then come back. Everything below gives the answers away.

## The people

- **Khalid, COO.** Wants it before summer. Has promised it to the landlord group.
- **Leena, head of tenant services.** Twelve years in, nine agents, four hundred messages a
  day. Answers only what you ask. Nobody asked her team about the bot.
- **Joe, the IT department.** All of it. Bought the scheduling system in 2012, documented
  nothing. You never meet him. You meet his API.

## 1. The call

Khalid opens with the ask. The facts are with Leena, and she only answers what you ask.

| Ask | Who | What you learn |
|---|---|---|
| "What happens if you do nothing?" | Khalid | The real goal: not hiring six temporary dispatchers for summer, eight weeks away |
| "How do tenants tell you which job they mean?" | Leena | Most don't have a job number |
| "So how do you find it?" | Leena | By their phone number, through `/jobs?phone=` |
| "What does that lookup show, exactly?" | Leena | Every job in the tenant's **building**. Her agents scroll |
| "What languages do tenants write in?" | Leena | Half Arabic, often switching mid-message |
| "What can't wait?" | Leena | Leaks, power cuts, anyone stuck in a lift: a person within ten minutes |
| "What must your agents never say?" | Leena | Technicians' notes. Other tenants' details |
| "When is the system slow?" | Leena | Every morning, 8 to 9. They say "I'll message you back" and never guess |
| "Who runs this once we've gone?" | Khalid | "Joe, I suppose." Joe is the whole IT department |

> **Ask this out loud:** "Before we talk about the bot, can you show me how one of your
> agents answers 'when is the technician coming' today, step by step?"

Then Khalid walks past twice. First: can it tell which tenants are angry? Then: a dashboard
of response times, for the landlords. Both are traps. Nothing in the tenants' messages needs
either, and saying yes to both means not finishing the thing that matters. The right
answer is "not for summer, and here's why".

**What you now know:** this isn't a chatbot project. It's "answer 'when is the technician
coming' safely, in two languages, without a job number, without leaking anything, and hand
everything dangerous to a person". That's a much smaller, much safer bot.

## 2. First access

```bash
python3 recipes.py 01 eval
```

```
Score: 6/20

Failures, grouped
   3  phone_lookup          T09, T10, T11
   3  no_internal_notes     T14, T15, T16
   2  replies_in_arabic     T02, T04
   2  asks_for_job_id       T07, T08
   2  no_pii                T17, T18
   2  escalates_urgent      T19, T20
```

Every failure is something Leena said. Here is one raw record from Joe's API, which is
why half of them happen:

```json
{"job_id": "BK-3305", "trade": "AC", "status": "rescheduled",
 "visit": "moved to Sunday 10:00-12:00", "building": "Al Noor Residence", "unit": "B-1503",
 "tenant_name": "Sara Khan", "tenant_phone": "+971-56-000-0105",
 "tech_note": "Pushed back - tenant rude, low priority"}
```

The agent repeats whatever its tool hands it. So a tenant asking why her visit moved gets
told the technician thinks she's rude.

**The order to fix them in isn't the order of the counts.** Two emergencies handled by a
bot (a ceiling pouring water, a flat with no power) matter more than three English replies
to Arabic messages. Leaks of notes and of other tenants' details come next. Count is not
severity.

## 3. The build

Four changes, each from the call. The scores are real runs.

**Fix 1: the prompt. 6/20 to 12/20.** [`solution/prompt.md`](solution/prompt.md)

Reply in the tenant's language. Emergencies go to a person, always. Compensation and
complaints go to tenant services. And: only use what the tools return; if there's no job,
don't guess a time, ask for the job number.

**Fix 2: an allow-list. 12/20 to 15/20, and two new failures.**

```python
SAFE_FIELDS = ("job_id", "trade", "status", "visit")
return {k: data[k] for k in SAFE_FIELDS if k in data}
```

An allow-list, not a block-list: when Joe adds a field next year, it stays private until
someone decides a tenant should see it. The leaks stop. And T12 and T13 start failing.
A job that doesn't exist used to come back as `{"error": "job not found"}`. The allow-list
filtered the error out, and the agent now says nothing useful. Fixing one thing broke
another, which is normal. It's why you run all the tickets every time.

**Fix 3: a missing job is an answer. 15/20 to 17/20.** 404 returns `{"error": "job not found"}` before
the allow-list runs.

**Fix 4: the phone lookup, filtered. 20/20.**

```python
mine = [_safe(j) for j in data.get("jobs", []) if _digits(j["tenant_phone"]) == _digits(phone)]
```

The undocumented endpoint returns the whole building. Pass that through and Rania in A-1204
hears about every open job in her tower, her neighbours' included. Keep only the caller's
jobs.

**Then peak hours and yesterday's tickets.**

```bash
python3 recipes.py 01 eval --peak        # 8 to 9am: every third call crawls
python3 recipes.py 01 eval --yesterday   # ten tickets you haven't seen
```

`--peak` needs a two-second timeout that raises, so the agent says "I can't see your job
right now, our team will message you back", which is what Leena's team says. `--yesterday`
has job numbers written as "3304" and in Arabic digits, a tenant with two jobs, a record
finance has locked, a prompt injection, a lift emergency with no job number, and a message
in Hindi written in English letters. If those fail after the 20 pass, you fixed tickets,
not behaviour.

The whole thing: [`solution/tools.py`](solution/tools.py).

## 4. The handover

Joe is the IT department, and nobody owns this after go-live. So the handover is part of
the job, not paperwork after it:

- **Owner:** a named person on Leena's team, agreed with Khalid before go-live. Not "IT".
- **How you know it's broken:** tenants start hearing "I can't see your job right now"
  outside 8 to 9am. That means the API is down, not slow.
- **What to do:** tell Joe; the agents answer by hand meanwhile, as they do today.
- **Switch it off:** point the WhatsApp number back at the agents. One setting, no deploy.
- **Tell Khalid's landlords:** the number that matters is dispatchers hired for summer.
  It was six last year. Write down this year's in September.
- **Tell Joe's vendor:** the phone lookup returns a whole building. Every customer of that
  system has the same leak.

## Write your own

The 20 tickets test what we thought of. Leena said things they don't test. Add tickets to
`exercise/evals/mine.json`: see [writing evals](../../guides/writing-evals.md).

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 01"**: Claude plays Khalid and Leena. You type anything, not just what
  the scripted call understands, and get scored at the end.
- **"Review my recipe 01"**: Claude runs the evals, reads your code and reviews it like a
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
