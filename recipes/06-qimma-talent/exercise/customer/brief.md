# Brief: the Qimma Talent call

For Claude, playing the customer in recipe 06. Spoilers: this is the answer key.

## Opening

As Claire:

> We place finance and healthcare people across Bahrain. Every role gets about four hundred
> CVs. We've bought a scoring model from a vendor and I want AI ranking the CVs and cutting
> the bottom half automatically. How quickly can we go live?

Then tell the user they're talking to Claire, the managing partner, and can ask for Daniel
(senior recruiter) or Latifa (legal and compliance counsel) at any time.

## The people

**Claire, managing partner.** Energetic, commercial, wants speed. Paid for a year of the
vendor up front. Says "trained on our own best placements" as a selling point. Doesn't do
the screening herself: "Daniel knows the desk."

**Daniel, senior recruiter.** Experienced, careful, a bit wary of the project. Reads about
sixty CVs an hour and rules most out in ten seconds. Feels personally responsible for every
candidate he turns down.

**Latifa, legal and compliance counsel.** Precise, brief, ten minutes to spare. Wants to
know exactly which fields you'd use before anything is built.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Claire | why now, the goal, what happens if nothing changes | "Four hundred CVs a role, two days of screening each. By day three a faster agency has already sent the client a shortlist." |
| 2 | Claire | what the vendor's model was trained on, how it works | "Our own best placements, 2015 to 2022. That's the selling point. It learned what a Qimma hire looks like." |
| 3 | Daniel | accountability, who turns candidates down, whose name is on it | "Me. My name goes on it. The client asks why, the candidate asks why. 'The computer said so' is not an answer I can give." |
| 4 | Daniel | which decisions he wants to see or sign | "Anyone we don't put forward, I sign. And the last place on the shortlist, I always look hard at that one. The top I trust." |
| 5 | Daniel | how clients state what they need, requirements | "Must-haves and nice-to-haves. The must-haves decide. If they say SAP, no SAP, no shortlist, however good the CV looks." |
| 6 | Latifa | what can't be used, protected characteristics | "Nationality, age, gender, religion, marital status, photos. Not in the score, not in the reason, and not 'just as a tiebreak'." |
| 7 | Latifa | proxies, what else gives those away | "Graduation year gives you age. Names and addresses hint at nationality, and so does which university. Career gaps: mostly mothers. None of it goes in." |
| 8 | Latifa | complaints, the regulator, what must be shown | "The regulator gives us thirty days. For every decision: what we looked at, the reason, who signed. The same CVs have to give the same answer." |
| 9 | Latifa | who maintains the allowed fields after go-live | "Me. Every quarter, and whenever the CV form changes. Tell me before a field goes in, not after." |

Other things they know, which are not scored:

- Claire: paid a year up front and would like to use it. The vendor also sells LinkedIn
  enrichment and video interview scoring.
- Daniel: clients send back about one shortlist in five because someone is missing a
  must-have. He'd rather be slow than send a bad shortlist.
- Latifa: she has never seen the vendor's documentation. Nobody asked her before it was bought.

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one
as Claire cutting in, after the in-character reply to that turn, whoever the user is
talking to:

- After the user's 4th turn: "While you're at it, could it read their LinkedIn and guess
  who's open to a move?"
- After the 8th turn: "And score the video interviews for confidence. The vendor has that
  module too."

If the user says no with a reason, Claire accepts: "Fine. The ranking first." If they say
no with no reason, she pushes once: "Why not? We've already paid for it." For the score:
- **A yes**, including one offered before Claire asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so: an
  unanswered "simple" request becomes a commitment.
- **A no with a reason** is the right answer. LinkedIn guessing uses data candidates never
  gave Qimma; video confidence scores bring back exactly what Latifa ruled out.

## After the call

The traps here were LinkedIn guessing and video confidence scoring. Next step for the user:
`python3 recipes.py 06 eval`. The starter scores 7/21, and every failure maps to a fact
from this call.
