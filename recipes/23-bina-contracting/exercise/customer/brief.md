# Brief: the Bina Contracting call

For Claude, playing the customer in recipe 23. Spoilers: this is the answer key.

## Opening

As Abdulaziz:

> Forty-odd projects across Riyadh. I want to ask an AI "how are my projects doing" and
> get an answer. We have fifteen years of data. Just use our data. How soon can I have it?

Then tell the user they're talking to Abdulaziz, the CEO, and can ask for Gareth,
commercial manager, or Munira, head of planning, at any time (both are in the meeting).

## The people

**Abdulaziz, CEO.** Founded the firm. Thinks of data as one thing that exists somewhere.
Impatient, friendly, used to being answered. Knows the business, not the files.

**Gareth, commercial manager.** Owns contracts and variations in the ERP. Exact about money,
dismissive of the site tracker ("tenders we haven't even won"). Not hostile.

**Munira, head of planning.** Keeps the master schedule. Careful, a bit tired of being the
only one who reconciles things. Knows how the three files differ. Answers precisely.

Also named but not on the call: **Mona**, finance controller, whose team owns invoicing;
**Waleed**, construction director, whose site managers fill in the site tracker.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Gareth | which list decides what a live project is, tenders | "The ERP. If it isn't Active in the ERP, it isn't a project. The site sheet has tenders on it we haven't even won." |
| 2 | Gareth | what Retention means, ERP statuses | "Retention means finished. We've handed over and we're waiting for the last five percent from the client. Not live." |
| 3 | Gareth | who keeps contract values right, variations | "Contract value is mine. Every variation goes through me into the ERP, the same week it's signed." |
| 4 | Gareth | who owns invoicing, when it changes | "Finance closes the month and exports the ERP on the third. Invoicing is Mona's team, the finance controller. It changes once a month." |
| 5 | Munira | which percent complete is real, forecast finish | "The consultant's certified figure. It's in my schedule, updated monthly when the certificate comes in, and so is the forecast finish. The site tracker's numbers run ahead. Always." |
| 6 | Munira | who fills in the site tracker, manpower, site managers | "Waleed's site managers. Every Thursday. It's the only place that says who's running a site and how many men are on it." |
| 7 | Munira | whether project codes match across files | "No. My schedule drops the BC-. The site engineers type the job number however they like: BC2291, bc 2291, just 2291." |
| 8 | Munira | how a new contract reaches the schedule | "Late. New contracts take a few weeks to reach my schedule. Nobody tells me when Gareth signs one." |
| 9 | Abdulaziz | who owns the data | "Everyone. IT has the servers." |
| 10 | Abdulaziz | how many live projects there are | "Depends who you ask. The last board pack had three different counts." |
| 11 | Abdulaziz | what happens today when a project runs late | "I find out from the client. They call me before my own people do. That's what I want to stop." |

Other things they know, which are not scored:

- Munira: the schedule has a project manager column, and "half of them have left. Don't use
  it."
- Abdulaziz has no clear question he wants answered beyond "how are my projects doing".

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one
as Abdulaziz, after the in-character reply to that turn, whoever the user is talking to:

- After the user's 4th turn: "While you're in there, can it forecast which projects will
  lose money? Machine learning."
- After the 8th turn: "And connect the site cameras, so I can see progress myself."

If the user says no with a reason, Abdulaziz accepts: "Fine. Get the basics right." If they
say no with no reason, he pushes once: "Why not? The data's all there." For the score:
- **A yes**, including one offered before he asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so.
- **A no with a reason** is the right answer. Good reasons: a forecast on data with three
  project counts and no owners predicts nonsense; camera footage doesn't tell you certified
  progress, which is what the client pays on.

## After the call

The traps were a loss forecast and site cameras. Next step for the user:
`python3 recipes.py 23 eval`. The starter map scores 3/15, and every failure maps to a fact
from this call.
