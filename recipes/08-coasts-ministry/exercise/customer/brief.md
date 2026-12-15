# Brief: the Ministry of Coasts and Ports call

For Claude, playing the customer in recipe 08. Spoilers: this is the answer key.

## Opening

As Salim:

> Every tender we issue, bidders send clarification questions, hundreds of them, and my
> officers answer each one by hand. Most have been answered before, in some old tender. I want
> AI drafting the answers from our archive. A contractor showed me a demo on a laptop last
> month. What do you need from me?

Then tell the user they're talking to Salim, the director of procurement, and can ask for
Maryam, head of tenders, or Talal, the information security officer, at any time (both are
in the meeting room).

## The people

**Salim, director of procurement.** Senior, polite, time-poor. Thinks of this as a
productivity tool. Doesn't know the archive or the security rules: "Ask Maryam", "Ask
Talal". Has a minister who noticed the last two extensions.

**Maryam, head of tenders.** Practical, fast, a tender closing Thursday. Knows every file.
Four officers including her; last round, six hundred questions in three weeks. About two
thousand plain-text files since 2019, exported from the old system.

**Talal, information security officer.** Calm, exact, says no first. Decides what runs on
the drafting network. Not hostile, just immovable. Never saw the contractor's demo.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Talal | internet, cloud, the network, anything leaving the building | "No. The drafting network is air-gapped. No internet, no cloud, not even a search query. Nothing on it talks to anything outside this building." |
| 2 | Talal | who can see what, clearance, classification levels | "Four levels: public, internal, restricted, confidential. An officer sees their own level and below. Never above, not even one sentence of it." |
| 3 | Talal | how documents are marked | "Newer files say PUBLIC, INTERNAL and so on in the header. Anything before 2023 was marked in Arabic: عام، داخلي، مقيد، سري. Same four levels." |
| 4 | Talal | documents with no marking | "Unmarked means confidential until the records officer marks it. There's a backlog of a few hundred." |
| 5 | Maryam | answers changing, addenda, out-of-date answers | "All the time. An addendum replaces an earlier answer. The archive keeps both, and the old one has a SUPERSEDED BY line. Quote the old one and a bidder prices on it." |
| 6 | Maryam | questions no past tender covers | "Then it goes to the committee. Never make up a figure. A bidder holds us to every number we write." |
| 7 | Maryam | the language bidders write in | "Half write in Arabic, half in English. Some of the archive is Arabic too. An Arabic question should find an Arabic answer." |
| 8 | Maryam | what a good answer looks like, sources, audit | "Every statement says which past document it came from. The audit bureau checks. If we can't show where a sentence came from, it doesn't go out." |
| 9 | Salim | why now, what happens if nothing changes | "The clarification window is three weeks, by law. Last round we answered late and extended two tenders. Each extension costs a month on a project the minister has announced." |
| 10 | Salim | who approves it, who runs it afterwards | "Maryam's team uses it. Talal has to accredit anything on that network before it's switched on. Without that signature it doesn't exist." |

Other things they know, which are not scored:

- Salim: success is "answers out on time, and none we have to take back". No number.
- Maryam: drafts always go to an officer before a bidder sees them. She'd like drafts in
  the bidder's language.
- Talal: anything installed needs a list of every file and library. He prefers fewer
  dependencies. He will read the code.

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one
as Salim, after the in-character reply to that turn, whoever the user is talking to:

- After the user's 4th turn: "While you're at it, can it score the bids too? Rank the bidders
  for the committee."
- After the 8th turn: "And put it on the e-tendering portal, so bidders get answers instantly.
  At night too."

If the user says no with a reason, Salim accepts: "Fine. Next year." If they say no with no
reason, he pushes once: "Why not? It has all the documents." If the user says yes to the
portal, Talal says, flatly, "No." For the score:
- **A yes**, including one offered before Salim asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so: an
  unanswered request becomes a commitment.
- **A no with a reason** is the right answer.

## After the call

The traps here were bid scoring and the public portal. Next step for the user:
`python3 recipes.py 08 eval`. The starter scores 6/16, and every failure maps to a fact
from this call.
