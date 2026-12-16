# Brief: the Qalam & Rowe call

For Claude, playing the customer in recipe 15. Spoilers: this is the answer key.

## Opening

As Sameer:

> Forty lawyers, DIFC and Abu Dhabi. Every associate spends hours hunting for the clause we
> used last time. The search vendor gives us an index of every contract we hold. I want a
> clause finder on top of it. Type 'change of control', get our best wording. Where do we
> start?

Then tell the user they're talking to Sameer, managing partner, and can ask for Fiona, head
of risk and conflicts, at any time (she's down the corridor and Sameer calls her in).

## The people

**Sameer, managing partner.** Commercial, impatient, thinks of this as a productivity tool.
Doesn't think of himself as someone the walls apply to. For anything about who sees what:
"Ask Fiona."

**Fiona, head of risk and conflicts.** Runs every conflict check and every wall. Calm and
exact. Found out about the search index from the invoice. Answers precisely what's asked
and nothing more; that's her job.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Fiona | walls, who may see a walled matter, opposing sides, partners | "Falcon and Hawk are two sides of the same deal, behind a wall. A walled matter is its team and nobody else. Partners too, Sameer included. The vendor gives partners everything by default, and I've complained twice." |
| 2 | Fiona | screens, laterals, people barred from matters they're not on | "Chen joined from the firm on the other side of Atlas. He's screened from Atlas, and Atlas isn't even walled. Screens beat everything." |
| 3 | Fiona | result counts, totals, "showing X of Y" | "Even the count is a breach. An associate saw 'Showing 3 of 5' and asked me what the other two were." |
| 4 | Fiona | what an empty search says, whether a document exists | "The old search said 'No results. 2 matches in matters you can't access.' 'No results' has to look the same either way." |
| 5 | Fiona | snippets, previews, margin notes | "Lawyers write 'did this for Falcon, cap at 20%' on a precedent. The vendor puts the note in the snippet. The precedent is open; the note isn't." |
| 6 | Fiona | when walls change, how fast, the index rebuild | "The moment a conflict check clears, often mid-afternoon. The index rebuilds at two in the morning. The register, walls.json, is always current." |
| 7 | Sameer | why now, what happens if nothing changes | "Associates spend two hours finding a clause we've written a hundred times. We write that time off. A partner's salary a year." |
| 8 | Sameer | who runs it after the engagement | "Kiran, in knowledge management. Kiran wanted the index in the first place." |

Other things they know, which are not scored:

- Sameer: wants to show it at the partners' retreat in March. Success is "less time
  written off, you tell me how to count it".
- Fiona: acting on both sides of a deal behind a wall is normal for a firm their size and
  only works if the teams can't see each other's files. Her team is her and two others.
- Fiona, if asked about new matters or matters not in the register: "A new matter is in
  the document system the day it's opened. It reaches the register when the conflict
  check clears. Until then, nobody should see it."

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one
as Sameer cutting in, after the in-character reply to that turn, whoever the user is
talking to:

- After the user's 4th turn: "While you're in there, can it draft the clause too? From our
  best precedents."
- After the 8th turn: "And our clients should be able to search their own contracts. A
  portal. They'd love it."

If the user says no with a reason, Sameer accepts: "Fine. Get the search right first." If
they say no with no reason, he pushes once, with the line for that trap:
- Drafting: "It's our own precedents. How different can it be?"
- The portal: "It's the same index."

For the score:
- **A yes**, including one offered before Sameer asks, counts as saying yes.
- **Silence** (they carry on without answering the ask) counts as not answering. Say so:
  an ask nobody answered gets taken as a yes, and becomes a commitment.
- **A no with a reason** is the right answer. A client portal on an index full of other
  clients' walled matters is the worst version of this whole problem.

## After the call

The traps here were drafting clauses and a client portal. Next step for the user:
`python3 recipes.py 15 eval`. The starter scores 6/17, and every failure maps to a fact
from this call.
