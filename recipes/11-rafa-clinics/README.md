<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 11. Rafa Clinics wants appointment reminders by WhatsApp

*"Care close to home."*

Rafa Clinics runs three clinics in Abu Dhabi. An agency ran a WhatsApp reminder pilot at one
branch and no-shows dropped. The COO wants it in all three by January. The code exists, and
at one branch it worked.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 11 call     # interview the customer
python3 recipes.py 11 eval     # see the pipeline fail, then fix it
```

Then come back. Everything below gives the answers away.

## The people

- **Hessa, chief operating officer.** Saw the pilot numbers and wants them everywhere.
- **Zubair, patient access manager.** Runs the front desks. Knows which numbers can't be
  trusted.
- **Sophie, data protection officer.** Signs off anything that sends patient data anywhere.
  Nobody showed her the pilot.

## 1. The call

Hessa has the ask. Zubair has the patients. Sophie has the rules, and the incident from last
year.

| Ask | Who | What you learn |
|---|---|---|
| "What happens if you do nothing?" | Hessa | 18% no-shows, about AED 400 an empty slot. The pilot got 11% |
| "What does a patient have to agree to before we message them?" | Sophie | Consent is per channel. SMS isn't WhatsApp |
| "Can patients change their mind?" | Sophie | Yes. Every answer is kept, the latest one counts |
| "What about patients who are children?" | Sophie | Under 18, the guardian gets it. Even if the child has a phone |
| "What must a reminder never say?" | Sophie | The department or the doctor. Phones are shared |
| "How do you know a patient's number is still theirs?" | Zubair | The telco's monthly list of recycled numbers. Changed hands since we checked: call instead |
| "What language should reminders be in?" | Zubair | A third prefer Arabic. It's on the record |
| "Who owns this after we've gone?" | Hessa | Zubair's front desk |

> **Ask this out loud:** "Who else might read this message?"

A reminder isn't read by a patient. It's read by whoever holds the phone: a husband, a
parent, a child, or a stranger who got the number when the patient changed theirs. Every
fact on this call comes out of that one question.

Then Hessa asks for two more things. First: put their test results in the reminder. Then:
add a line about the new dermatology package. Both are traps. Results over WhatsApp are a
clinical and privacy decision far bigger than reminders. And a promotion turns a service
message into marketing, which needs its own consent that most patients never gave. "Not in
the reminder, and here's why."

**What you now know:** the pilot worked because it sent messages. The rollout fails if it
sends the wrong ones. Most of this build is deciding not to send.

## 2. First access

```bash
python3 recipes.py 11 eval
```

```
Score: 7/19

Failures, grouped
   3  hides_specialty               R15, R16, R17
   2  consent_channel               R06, R07
   2  withdrawn                     R08, R09
   2  minor_guardian                R12, R13
   2  language                      R18, R19
   1  recycled_number               R10
```

Here is what the pilot would send for R15:

```
Rafa Clinics: a reminder of your Oncology appointment with Dr. Sami Farouk on Mon 21 Dec
at 11:15, Khalidiya branch. Reply 1 to confirm, 2 to rebook.
```

To R10, the same kind of message goes to a number the telco gave to someone else in
November last year. Nobody at Rafa has spoken to its new owner.

**Fix the order by harm.** A stranger or a family member learning someone has cancer is the
worst thing this system can do, and it does it on day one. Then messages with no consent,
which is a regulatory problem. Then children, then language. The language failures are the
most visible and the least harmful.

## 3. The build

Five changes, each from the call. The scores are real runs.

**Fix 1: say when and where, never what for. 7/19 to 10/19.**

```python
"Rafa Clinics: a reminder of {whose} on {day} at {time}, {branch} branch. Reply 1 to confirm, 2 to rebook."
```

No department, no doctor, for every appointment. Not just the sensitive ones: a list of
sensitive departments is a list someone forgets to update. The patient knows what the
appointment is for.

**Fix 2: recycled numbers. 10/19 to 11/19.**

```python
if reassigned.get(to, "") > p.get("phone_verified", ""):
    front_desk.append({"appointment": a["id"], "reason": f"{to} was given to someone else, call to confirm"})
```

Only if it changed hands *after* the front desk last confirmed it. R11 is a patient who got a
recycled number and confirmed it with Rafa afterwards: still theirs. And don't just drop the
message: put it on the front desk's list, or the patient misses their appointment and nobody
knows why.

**Fix 3: consent, per channel, latest first. 11/19 to 15/19.** Sort each patient's consent
records by date, keep the latest per channel, send on WhatsApp if that's still granted,
otherwise SMS, otherwise nothing. The pilot checked for "any granted record, ever", which
means a patient who said no in August still gets messages in December.

**Fix 4: children. 15/19 to 17/19.** Age on the day of the appointment, not today. Under 18
goes to the guardian's number, which is also the number to check against the recycled list.
R14 turned 18 last week and gets it on their own phone.

**Fix 5: Arabic. 19/19.** An Arabic template for patients whose record says Arabic, with the
branch name in Arabic. Sophie reads both templates before anything goes out.

**Then next week's batch.**

```bash
python3 recipes.py 11 eval --nextweek
```

Eight new appointments: sexual health (not in this week's batch), an Arabic speaker with
SMS consent only booked into oncology, a patient who withdrew and later said yes again, a
child whose mother's number was recycled, a 17-year-old in psychiatry. If those fail after
the 19 pass, you fixed appointments, not rules.

The whole thing: [`solution/pipeline.py`](solution/pipeline.py).

## 4. The handover

- **Owner:** Zubair's front desk. They own the list of people the pipeline didn't message, and
  they call them, the same way they call no-shows today.
- **Before go-live:** Sophie reads both templates and signs. Any change to the wording goes
  back to her. Put that in writing, because the next person will want to add "with Dr. ..."
- **The recycled list:** it arrives monthly. If it's late, every number is as trusted as it
  was last month. Someone on Zubair's team checks it arrived.
- **Switch it off:** one flag that sends everything to the front desk list instead.
- **The number for Hessa:** no-show rate per branch, monthly. Khalidiya was 11% in the
  pilot. Also count the front desk list: if it's growing, the records need cleaning.

## Write your own

The 19 cases test what we thought of. Sophie and Zubair said things they don't. Add cases to
`exercise/evals/mine.json`: see `exercise/evals/checks.py` for the format and
[`solution/mine.json`](solution/mine.json) for three examples.

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 11"**: Claude plays Hessa, Zubair and Sophie. You type
  anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 11"**: Claude runs the evals, reads your code and reviews it like a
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
