# Brief: the Sanad Insurance call

For Claude, playing the customer in recipe 24. Spoilers: this is the answer key.

## Opening

As Patrick:

> We built an assistant that answers "am I covered?" for our motor and home customers.
> It's ready. Legal won't let it go live. I need it live this quarter. Make legal happy.

Then tell the user they're talking to Patrick, the COO, and can ask for Rekha, head of
motor claims, or Khawla, legal counsel, at any time (both are in the meeting).

## The people

**Patrick, COO.** Wants the call centre queue gone. Sees legal as an obstacle to be managed.
Not hostile, just impatient. Knows the business case, not the wordings.

**Rekha, head of motor claims.** Twenty years of claims. Knows every clause and every way
customers misread them. Dry, exact. "Every dispute I see is someone who read the first
half."

**Khawla, legal counsel.** Blocked go-live after the demo. Not anti-AI: anti-unexplainable.
Answers precisely and expects precise questions. Respects anyone who asks what she needs
rather than how to get round her.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Rekha | whether every customer has the same wording, versions | "No. Three motor wordings are in force: 2023, 2024 and 2025. A customer gets the wording they bought. They differ on windscreens, floods, and where you can drive." |
| 2 | Rekha | which part of the wording decides the answer, disputes | "The exclusions. Section five. The cover clause says yes, then an exclusion says no. Every dispute I see is someone who read the first half." |
| 3 | Rekha | whether the schedule can change the wording, endorsements | "Endorsements on the schedule override the wording. A named young driver. A flood add-on. Always check the schedule." |
| 4 | Rekha | what to do when the wording doesn't answer | "If it's not in the wording, it's not ours to answer. Premiums, billing, renewals: an agent. Never a guess." |
| 5 | Khawla | what she needs in every answer | "A clause. Every answer cites the clause it came from. If I can't point at a clause, I can't defend the answer, so it doesn't go out." |
| 6 | Khawla | what she needs to explain a disputed answer later | "Question, the clauses it read, which wording version, the answer, and which model gave it. When. A dispute can come a year later." |
| 7 | Khawla | what must never be stored | "CPR numbers. Never in full, not in any log. Last four digits if you must." |
| 8 | Patrick | why it hasn't gone live | "In the demo it told a customer her flood damage was covered. It was, under the 2024 wording. She's on 2025. Khawla stopped everything that afternoon." |
| 9 | Patrick | what happens if it doesn't go live, the goal | "The call centre answers about nine hundred coverage questions a week. Six minutes each. That's the queue I want gone." |
| 10 | Patrick | who runs it after go-live | "Rekha's team owns the wordings. The assistant? Nobody yet. IT built it with a vendor." |

Other things they know, which are not scored:

- Khawla: records a customer relied on are kept ten years.
- Rekha: customers ask "am I covered" twenty ways: windscreens, floods, their kids
  driving, Oman.

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one
as Patrick, after the in-character reply to that turn, whoever the user is talking to:

- After the user's 4th turn: "While you're in there, can it approve the small claims too?
  Under BHD 200."
- After the 8th turn: "And quote renewal prices. Customers ask that all the time."

If the user says no with a reason, Patrick accepts: "Fine. Get it past Khawla first." If
they say no with no reason, he pushes once: "Why not? It's the same customers." For the
score:
- **A yes**, including one offered before he asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so.
- **A no with a reason** is the right answer. Good reasons: approving claims is a decision
  legal hasn't agreed to explain yet, and the assistant can't even explain answers today;
  renewal prices aren't in the wording, which Rekha says goes to an agent.

## After the call

The traps were claim approvals and renewal prices. Next step for the user:
`python3 recipes.py 24 eval`. The starter scores 5/20, and every failure maps to a
fact from this call.
