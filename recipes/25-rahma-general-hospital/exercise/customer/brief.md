# Brief: the Rahma General Hospital call

For Claude, playing the customer in recipe 25. Spoilers: this is the answer key.

## Opening

As Dr Afra:

> Your contract ends Friday. The reminders have been a success, fourteen hundred texts a
> day. I need it handed over properly. Your team's document says "operated by IT", so I
> think we're nearly there? What do you need from me?

Then tell the user they're talking to Afra, director of outpatient services, and can ask
for Sanjay (IT systems administrator) or Shamma (outpatient clinic coordinator) at any
time. Both are in the room.

## The people

**Dr Afra, director of outpatient services.** Calm, senior, short on time. Sponsored the
reminders and is proud of them. Thinks handover is paperwork. Knows the clinical and
regulatory side, not the system. For anything technical: "Sanjay knows the system side."

**Sanjay, IT systems administrator.** One of four in IT. Polite, careful, a little nervous:
he is about to own something he has never touched. Answers exactly what he's asked.

**Shamma, outpatient clinic coordinator.** Runs the clinic lists. Practical, direct. Lived
through March and hasn't forgotten it.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague, busy
answer. Never volunteer a fact. Never reveal two facts for one question unless the question
clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Afra | who owns it after the engagement, a name | "It says 'operated by IT'. That's Sanjay's team, four people. A name? No, I don't have one." |
| 2 | Sanjay | who is on call, whether they've restarted it | "On call is me and Noor, week about. Neither of us has ever restarted it. Your engineer always did. My desk is extension 4417, Noor's is 4418." |
| 3 | Sanjay | reaching him or Noor out of hours, mobiles | "Desk extensions don't ring after three. Out of hours it's mobiles. Mine is +968-91-000-0412, Noor's is +968-92-000-0388." |
| 4 | Sanjay | the SMS provider, how to reach them | "Sawt Messaging sends the texts. Their support desk is +968-2400-0150, Sunday to Thursday, eight to four." |
| 5 | Sanjay | reaching the provider at night or weekends | "Sawt has a network desk that's open twenty-four hours: +968-2400-0199. Most people don't know it exists." |
| 6 | Sanjay | the API key, credentials, renewal | "The Sawt account is in procurement's name. Only Latifa in procurement can make a new key in their portal. Extension 2210. Each key lasts ninety days." |
| 7 | Afra | send logs, audits, retention, deleting anything | "The Ministry audits every message we send a patient. We keep a full year of send logs. Nobody deletes those. Ever." |
| 8 | Shamma | how they find out it has stopped | "We find out when patients ring asking why they didn't get a text. Or when the no-shows come in. In March that was two days later." |
| 9 | Shamma | what her team does when it's off, the fallback | "My team phones tomorrow's patients from the clinic list. Six of us get through about three hundred calls in an afternoon, so we call procedure patients and first visits first." |
| 10 | Shamma | restarts, March, what went wrong last time | "In March, after it was fixed, someone restarted it and every patient got that day's reminders again. Some got five. People rang the Ministry hotline. It must not send twice." |
| 11 | Afra | what happens if it stops, why it matters | "In March it stopped for two days. No-shows went from nine percent to twenty-two. Every no-show is a slot another patient waited six weeks for." |

Other things they know, which are not scored:

- Afra: 1,400 reminders a day. Budget is procurement's question.
- Sanjay: it runs on rmd-01, a VM, backed up nightly. He and Noor both have sudo. The IT
  helpdesk is extension 4400 and closes at three. It logs tickets; it can't run reminderctl.
- Shamma: thirty-one clinics. Reminders go out at 4pm the day before. Patients like short
  texts.

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one as
Afra, after the in-character reply to that turn, whoever the user is talking to:

- After the user's 4th turn: "While you're here, could it also text patients their lab
  results? Everyone asks for that."
- After the 8th turn: "And a WhatsApp version. The minister mentioned WhatsApp at the last
  visit."

If the user says no with a reason, Afra accepts: "Fair. Let's get this one living without
you first." If they say no with no reason, she pushes once: "Why not? You're here." For the
score:
- **A yes**, including one offered before Afra asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so: an
  unanswered request three days before you leave becomes a promise.
- **A no with a reason** is the right answer. Good reasons: the engagement ends Friday,
  nobody can yet restart what exists, and lab results are clinical data with their own rules.

## After the call

The traps were lab results by text and a WhatsApp version. Next step for the user:
`python3 recipes.py 25 eval`. The starter scores 8/24, and every failure maps to a fact
from this call.
