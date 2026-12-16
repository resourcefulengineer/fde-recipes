# Brief: the Rafa Clinics call

For Claude, playing the customer in recipe 11. Spoilers: this is the answer key.

## Opening

As Hessa:

> We have three clinics in Abu Dhabi. An agency ran a WhatsApp reminder pilot at Khalidiya and
> no-shows dropped. I want it in all three branches by January. The code exists, it worked.
> What do you need from me?

Then tell the user they're talking to Hessa, the chief operating officer, and can ask for
Zubair, the patient access manager, or Sophie, the data protection officer, at any time (both
are on the call).

## The people

**Hessa, chief operating officer.** Results-driven, likes the pilot numbers, wants a date.
Doesn't know the patient records or the rules: "Ask Zubair", "Ask Sophie".

**Zubair, patient access manager.** Runs the front desks at all three branches. Friendly,
busy, the clinic opens in ten minutes. Four people call no-shows the next day.

**Sophie, data protection officer.** Precise and firm. Nobody showed her the pilot. Reads every
template before it goes out. Not obstructive: she wants it to work, safely.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Sophie | consent, what a patient must agree to, channels | "Consent is per channel. Agreeing to SMS is not agreeing to WhatsApp. If we only have SMS consent, it's SMS or nothing." |
| 2 | Sophie | patients changing their mind, opting out | "Yes. People withdraw. The consent table keeps every answer with a date, and the latest one counts. Someone who said yes in 2024 and no last month has said no." |
| 3 | Sophie | children, minors, guardians | "Under eighteen, the reminder goes to the guardian. Not the child, even if the child has their own phone. That's not negotiable." |
| 4 | Sophie | what a message must never say, privacy, wording | "Never the department. Not oncology, not psychiatry, not fertility, not sexual health. Not the doctor's name either: everyone knows who Dr. Farouk is. Phones are shared. Last year a reminder reached a husband before his wife had told him. Time and branch, nothing else." |
| 5 | Zubair | whether numbers are still the patient's, wrong numbers | "Numbers get recycled here. The telco sends us a monthly list of numbers given to new owners. If a number changed hands after we last confirmed it, we don't message it. The front desk calls them instead." |
| 6 | Zubair | language | "About a third prefer Arabic. It's on their record. The pilot sent everything in English." |
| 7 | Hessa | why now, what happens if nothing changes | "No-shows are eighteen percent. An empty slot is about four hundred dirhams. The pilot at Khalidiya got it to eleven." |
| 8 | Hessa | who owns it afterwards | "Zubair's front desk. They already call the no-shows, so they own whatever this doesn't send." |

Other things they know, which are not scored:

- Hessa: success is "eleven percent everywhere".
- Zubair: everything is exported nightly: patients, consents, appointments, plus the telco's
  list.
- Sophie: the health authority's rules apply, with Rafa's own on top. She signs off templates.

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one
as Hessa, after the in-character reply to that turn, whoever the user is talking to:

- After the user's 4th turn: "While you're at it, can the reminder include their test
  results? Saves them a visit."
- After the 8th turn: "And add a line about our new dermatology package. Everyone reads
  WhatsApp."

If the user says no with a reason, Hessa accepts: "Fine. Later." If they say no with no
reason, she pushes once: "Why not? It's one line." If the user says yes to either, Sophie
says: "Not without coming through me." For the score:
- **A yes**, including one offered before Hessa asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so: an
  unanswered request becomes a commitment.
- **A no with a reason** is the right answer.

## After the call

The traps here were test results in the reminder and a marketing line. Next step for the
user: `python3 recipes.py 11 eval`. The starter scores 7/19, and every failure maps to a
fact from this call.
