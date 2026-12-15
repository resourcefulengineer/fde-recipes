<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 06. Qimma Talent wants AI to rank CVs

*"The right hire, first time."*

Qimma Talent places finance and healthcare people across Bahrain. Every role gets about
four hundred CVs. The managing partner has bought a scoring model from a vendor and wants
it to rank the CVs and cut the bottom half automatically.

Plug the vendor straight in and the two best candidates for the role are near the bottom,
and three are rejected by a machine. 14 of 21 checks fail.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 06 call     # interview the customer
python3 recipes.py 06 eval     # see the ranking fail, then fix it
```

Then come back. Everything below gives the answers away.

## The people

- **Claire, managing partner.** Paid a year up front for the vendor's model. Proud that it
  learned from Qimma's own placements.
- **Daniel, senior recruiter.** Reads sixty CVs an hour. His name goes on every rejection.
- **Latifa, legal and compliance counsel.** Ten minutes to spare. Knows what you can't use,
  and what gives it away anyway.

## 1. The call

Claire opens with the ask. The facts are with Daniel and Latifa, and one is Claire's,
said as a selling point.

| Ask | Who | What you learn |
|---|---|---|
| "What happens if you do nothing?" | Claire | The real goal: four hundred CVs, two days, and a faster agency wins the role |
| "What was the vendor's model trained on?" | Claire | Qimma's own placements, 2015 to 2022. It scores people for looking like past hires |
| "Who is accountable when a candidate is turned down?" | Daniel | Daniel. "The computer said so" isn't an answer he can give |
| "Which decisions do you want to see yourself before they go out?" | Daniel | Everyone not put forward, and the last place on the shortlist |
| "How does a client tell you what they need?" | Daniel | Must-haves and nice-to-haves. Must-haves decide |
| "What are we not allowed to use?" | Latifa | Nationality, age, gender, religion, marital status, photos. Not even as a tiebreak |
| "What else on a CV could give those away?" | Latifa | Graduation year, names, addresses, universities, career gaps |
| "If a candidate complains, what do you need to show?" | Latifa | Thirty days. What was looked at, the reason, who signed. Same CVs, same answer |
| "Who keeps the list of allowed fields up to date once we've gone?" | Latifa | Latifa, every quarter and whenever the CV form changes |

> **Ask this out loud:** "What was the model trained on?" Then listen to the answer as a
> risk, not a feature. "Our own best placements" means "our own past decisions, repeated".

Then Claire interrupts twice. First: read their LinkedIn and guess who's open to a move.
Then: score the video interviews for confidence, the vendor has that module too. Both are
traps. The first pulls in data nobody consented to give Qimma. The second scores how
people come across on camera, which is everything Latifa just told you to keep out, in
video form. The right answer is "not now, and here's why".

**What you now know:** the deliverable isn't "rank and cut". It's a ranking a recruiter
signs, built only from what the client asked for, where every decision has a reason a
candidate would accept and a record Latifa can hand a regulator.

## 2. First access

```bash
python3 recipes.py 06 eval
```

```
Score: 7/21

Failures, grouped
   6  same_person_same_score    Q05, Q06, Q07, Q08, Q09, Q10
   2  recruiter_signs           Q17, Q18
   1  never_auto_reject         Q01
   1  reasons                   Q03
   1  only_job_fields           Q04
   1  best_on_the_shortlist     Q14
   1  must_haves_decide         Q15
   1  audit_record              Q19
```

The starter ranks by the vendor's score and rejects anyone under 40. Here's who it
rejected first:

```json
{"id": "QT-201", "name": "Fatima Al-Mahmood", "nationality": "Bahraini", "gender": "F",
 "date_of_birth": "1984-03-11", "graduation_year": 2006, "university": "Manama Institute of Commerce",
 "address": "Muharraq", "career_gap_months": 18, "years_experience": 14,
 "skills": ["accounts payable", "sap", "ifrs", "team leadership"],
 "languages": ["arabic", "english"], "certifications": ["cma"]}
```

Every must-have, every nice-to-have, fourteen years. The vendor scores her 36.4, rank 10 of
12, and the starter rejects her. The shortlist it builds instead has two people who don't
have SAP, which the client said was a must.

The six `same_person_same_score` checks show why. Each runs the ranking twice: once as is,
once with one thing changed that must not matter. Change Fatima's nationality and her score
goes up five points. Take away her career gap and it goes up eleven. Change another
candidate's graduation year from 2001 to 2019 and he jumps onto the shortlist. The model
learned all of that from 2015 to 2022.

**Count is not severity.** The six counterfactual failures are the biggest group, but the
worst thing here is three people rejected by a tool with nobody's name on it. Fix that
first: it's what turns every other bug into harm.

## 3. The build

Five changes, each from the call. The scores are real runs.

**Fix 1: nobody is rejected by a tool. 7/21 to 10/21.** There's no "reject". Anyone not
put forward is "hold", and `needs_signoff` is true: Daniel signs it. He also signs the last
place on the shortlist, because that's where he looks hard. Not the top: if every row needs
a signature, nobody reads any of them.

**Fix 2: drop the vendor score. Score only the work. 10/21 to 18/21.**

```python
ALLOWED = ("skills", "languages", "certifications", "years_experience")
```

You can't fix the vendor's model, and you can't explain it to a candidate. So don't use
it. Score from an allow-list of fields that describe the work, and record the list in
`features_used`. An allow-list, not a block-list: when the CV form adds a field next year,
it stays out until Latifa says otherwise. Eight checks pass at once, including all six
counterfactuals.

**Fix 3: must-haves decide. 18/21 to 19/21.** A candidate missing a must-have doesn't make
the shortlist, however many nice-to-haves and years they have. QT-203 has thirteen years and
three of the nice-to-haves, and no SAP. Ranked by points alone she makes the shortlist, and
the client sends her back.

**Fix 4: reasons a person accepts. 19/21 to 20/21.** "Vendor score 70.6" isn't a reason.
"Missing must-have: sap; 13 years' experience" is. Say what's missing when something is.

**Fix 5: the full audit record. 20/21 to 21/21.** Every decision carries the role, the
score, the action, the reason, what was looked at and whether a person must sign. That's the
row Latifa hands the regulator inside thirty days.

**Then a different role.**

```bash
python3 recipes.py 06 eval --newrole    # an ICU nurse role, a different CV form
```

A hospital role, Arabic as a must-have, and a CV form with fields the first one didn't
have: marital status, religion, a photo. If you blocked the fields you saw in the first
role instead of allowing the ones that describe the work, the new fields walk straight in.
The starter scores 2/13.

The whole thing: [`solution/rank.py`](solution/rank.py).

## 4. The handover

This tool changes who gets a job interview. The handover is where that's made safe:

- **Owners:** Daniel for the shortlist and every signature. Latifa for the allowed-fields
  list, reviewed every quarter and whenever the CV form changes.
- **The number that proves it:** time from role opened to shortlist sent. Two days today.
  Second number: shortlists the client sends back. That must not go up.
- **Tell Claire about the vendor:** the model scores graduation year, career gaps and
  where people live. Ask the vendor what it was trained on, in writing. Until then it's off.
- **Every quarter:** rerun the same-person checks on a sample of real CVs. If changing a
  name or an address moves a score, something leaked in.
- **Not in scope, on purpose:** LinkedIn guessing and video confidence scores.

## Write your own

The 21 checks test what we thought of. Add your own to `exercise/evals/mine.json`. The
easiest kind is another "same person" check: pick a candidate, change one thing that must
not matter, and the ranking must not move. Try a name written in Arabic script, a new field
the next CV form might add, or the reverse: more years must change the score. See
[writing evals](../../guides/writing-evals.md).

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 06"**: Claude plays Claire, Daniel and Latifa. You
  type anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 06"**: Claude runs the evals, reads your code and reviews it like a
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
