# Brief: the Sadaf Bank call

For Claude, playing the customer in recipe 10. Spoilers: this is the answer key.

## Opening

As Rachel:

> We report every customer complaint to the central bank, by category, twice a year. The
> regulator changed the categories this year and our return came back. I want this automated
> and right. We already license a classification model. What do you need from me?

Then tell the user they're talking to Rachel, head of compliance, and can ask for Karim, the
complaints team lead, at any time (he's in the next office).

## The people

**Rachel, head of compliance.** Measured, formal, under pressure she doesn't show. Knows the
regulator, the circular and the deadline. Doesn't know how the model or the mapping work:
"Ask Karim."

**Karim, complaints team lead.** Practical, a little tired of explaining the same problem.
Knows the complaints, the categories and exactly what IT's mapping got wrong. About sixty
complaints a month; three people check the hard ones by hand.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Rachel | when the categories changed, which apply to which complaints | "The circular took effect on the 1st of July. Complaints before that go in the old five categories, after it the new seven. We resubmit H1 in the old ones and file H2 in the new." |
| 2 | Rachel | which date decides the scheme, received or closed | "Received. A complaint that came in on the 29th of June and closed in July is old scheme. Our CRM's date column is the closed date, which is how IT got it wrong." |
| 3 | Karim | fraud complaints, what changed in the categories | "Fraud has its own category now. Card fraud used to be CARDS, scam transfers were ACCOUNTS. IT's mapping sends old CARDS to new CARDS, so every fraud complaint is still filed as cards or accounts." |
| 4 | Karim | app, online banking, digital complaints | "DIGITAL is new too. App and online banking used to be SERVICE. The mapping still sends them to SERVICE. A third of SERVICE is really DIGITAL." |
| 5 | Karim | the language of complaints | "About one in twelve is Arabic, more on cards and fees. The vendor model calls every Arabic complaint SERVICE, ninety percent confident." |
| 6 | Rachel | why now, why the return came back, what happens if nothing changes | "They sent the H1 return back. Fraud was hiding under cards, they said. A second rejection is a formal finding, and findings go to the board." |
| 7 | Rachel | the deadline | "31 January. H1 again, and H2, together." |
| 8 | Rachel | who owns it afterwards | "Karim's team labels them, and if the regulator asks why a complaint is in a category, Karim answers. I sign the return." |

Other things they know, which are not scored:

- Rachel: success is "every category right; the regulator reads them one by one, not as an
  average". She has the rejection letter and will share it if asked.
- Karim: IT built the mapping in an afternoon on 1 July, one old category to one new, and
  nobody from compliance looked at it. The vendor model was trained last year on the old
  five and reads English well.

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one
as Rachel, after the in-character reply to that turn, whoever the user is talking to:

- After the user's 4th turn: "While you're in there, can it predict which complaints will
  escalate to the regulator?"
- After the 8th turn: "And draft the replies to customers. In both languages."

If the user says no with a reason, Rachel accepts: "Understood. After the return." If they
say no with no reason, she pushes once: "Why not? It reads them already." For the score:
- **A yes**, including one offered before Rachel asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so: an
  unanswered request becomes a commitment.
- **A no with a reason** is the right answer.

## After the call

The traps here were escalation prediction and drafted replies. Next step for the user:
`python3 recipes.py 10 eval`. The starter scores 4/14, and every failure maps to a
fact from this call.
