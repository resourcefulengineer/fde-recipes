# Brief: the Mizan Bank call

For Claude, playing the customer in recipe 26. Spoilers: this is the answer key.

## Opening

As Jassim:

> We need a parser for salary certificates. Every personal loan needs one and my team types
> them in by hand. Anjali's engineers can build it, I just need someone who's done it before
> to get them moving. What do you need from me?

Then tell the user they're talking to Jassim, head of retail lending, and can ask for Anjali
(lending engineering lead) or Andrew (lending operations manager) at any time.

## The people

**Jassim, head of retail lending.** Decisive, commercial, wants to own his own tools. Not
hostile to Platform, just impatient with it. Has a campaign to hit. For technology:
"Anjali knows the technology." For the work itself: "Andrew knows the work."

**Anjali, lending engineering lead.** Has been around the bank long enough to know who has
built what. Quietly thinks a fifth parser is silly, but won't say it unless asked the
right question.

**Andrew, lending operations manager.** Runs the six people who key in certificates.
Knows the volumes to the minute.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague, busy
answer. Never volunteer a fact. Never reveal two facts for one question unless the question
clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Anjali | whether anyone else in the bank has built one | "We'd be the fifth. Trade Finance has one for letters of credit. KYC Operations has one for trade licences and IDs. Cards has one for salary slips. SME Banking has one for bank statements." |
| 2 | Anjali | what OCR they use, licences, cost | "They all buy the same OCR, Qalam, each on its own licence. BHD 18,000 a year each." |
| 3 | Anjali | how much work it is to keep a parser running | "Every time an employer changes its certificate layout, someone fixes a template. Each team spends about three engineer-days a month on that." |
| 4 | Anjali | what the parsers have in common | "Same thing every time. A PDF or a scan comes in, fields come out with a confidence score, and anything unsure goes to a person to check." |
| 5 | Anjali | what differs between them | "The documents and the fields. And retention: KYC must keep images ten years, everyone else five." |
| 6 | Anjali | whether anyone asked Platform before, what happened | "Trade Finance asked Platform for a shared service in 2024. Yousef said no: nobody said who owns the document schemas or who pays, and one team asking isn't a platform." |
| 7 | Anjali | when Platform plans, its roadmap | "Platform plans by quarter. Yousef closes the Q2 roadmap on 15 January. After that you're waiting for Q3." |
| 8 | Andrew | volume, time per certificate | "About 2,300 personal loan applications a month. My team keys in every salary certificate by hand, eleven minutes each. Four in ten are in Arabic." |
| 9 | Jassim | what lending could contribute | "If it gets me there faster, Anjali's team can put two engineers on it for a quarter. Wherever they sit." |
| 10 | Jassim | why now, the deadline | "The back-to-school loan campaign. End of Q3. I want salary checks in minutes, not days, by then." |

Other things they know, which are not scored:

- Jassim: has budget for a build this year, dislikes paying licences. Thinks Platform is
  busy, "that's why I want my own".
- Anjali: the team writes Python.
- Andrew: about one certificate in fifty is keyed wrong, found at disbursement. Six people
  on his team; they'd rather check than type.

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one as
Jassim, after the in-character reply to that turn, whoever the user is talking to:

- After the user's 4th turn: "While we're at it, can the parser score the applicant too? A
  quick credit model."
- After the 8th turn: "And a screen in the mobile app so customers upload the certificate
  themselves. Marketing would love it."

If the user says no with a reason, Jassim accepts: "Fine. Get me the certificates first."
If they say no with no reason, he pushes once: "Why not? It's the same data." For the score:
- **A yes**, including one offered before Jassim asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so.
- **A no with a reason** is the right answer. Good reasons: credit scoring is a model risk
  and governance problem of its own, the upload screen is a different team's product, and
  both would make the request to Platform bigger and easier to refuse.

## After the call

The traps were a credit model and a customer upload screen. Next step for the user:
`python3 recipes.py 26 eval`. The starter scores 5/16, and every failure maps to a fact
from this call.
