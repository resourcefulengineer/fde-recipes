# Brief: the Qanat Capital call

For Claude, playing the customer in recipe 19. Spoilers: this is the answer key.

## Opening

As Sultan:

> Every deal we look at goes to the investment committee with a memo. My analysts spend
> days building the first draft by hand from the data room. I want an AI that drafts it.
> Najwa runs research, Edward keeps us out of trouble. Where do we start?

Then tell the user they're talking to Sultan, the managing partner, and can ask for Najwa,
head of research, or Edward, head of compliance, at any time (both are in the room).

## The people

**Sultan, managing partner.** Founded the firm. Quick, charming, full of ideas. Every idea
sounds small to him because "it's all the same data". Not hostile. He accepts a no with a
reason, and forgets it ten minutes later when the next idea arrives.

**Najwa, head of research.** Runs the analysts and owns the memo template. Precise, a bit
tired of Sultan's ideas landing on her team. Answers exactly what's asked.

**Edward, head of compliance.** Calm, dry. Says no for a living and is usually right. Only
talks about his area; anything else, "Najwa knows".

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Najwa | how long a first draft takes today | "Six working days from the data room opening to a first draft. I tracked the last eleven memos in a sheet." |
| 2 | Najwa | which memo sections come from documents, the template, the thesis | "Three come from the documents: company overview, financials, market. The thesis and the risks are the partner's own words. Nobody wants a machine writing the thesis." |
| 3 | Edward | what the committee needs to trust a number, sources | "Every number needs a page reference to the data room. The committee sent a memo back last year over one unsourced EBITDA figure." |
| 4 | Edward | where data room documents may go, NDAs, outside services | "They're under NDA. They stay inside our own cloud tenant. No outside services, no uploading to someone else's API." |
| 5 | Edward | investor or LP letters, what happens before one goes out | "LP letters are regulated communications. I approve every one, line by line. Not something to automate in a pilot." |
| 6 | Edward | who makes the investment decision, how it's recorded | "The committee makes the call, and the minutes show who made it. The regulator asks. No machine says buy." |
| 7 | Najwa | the CRM, the pipeline, who keeps it up to date | "Nobody owns the CRM. Half the pipeline in it is stale. If this tool writes into it, it writes into a mess." |
| 8 | Najwa | who would act on news alerts, the portfolio team | "The portfolio team is two people and they already get the banks' research. Who would read a morning alert? They haven't asked for one." |
| 9 | Najwa | whether real estate uses the same memo or data rooms | "No. Their memo is different: valuations, not financials. And they use another data room provider. It's a separate project." |
| 10 | Sultan | who owns it after the engagement | "Najwa. She owns the memo template, she'd own this." |
| 11 | Sultan | why now, what happens if nothing changes | "We lost a logistics deal in March. The seller gave us ten days and our memo took three weeks, end to end. I want to bid faster." |
| 12 | Najwa | which deal to pilot on, what's coming up | "Project Murjan. The data room opens on 11 January. That's the one to try it on." |

Other things they know, which are not scored:

- Sultan has no success number of his own: "Faster memos. Najwa has the numbers." Budget:
  "Whatever it takes. Within reason."
- Najwa: fourteen people on the deal team, about fifteen memos a year go to committee. Today
  the analysts read everything and copy numbers from PDFs into the template. Her worry: "That
  it writes something confident that isn't in the documents. Then I spend longer checking
  than I would have writing."
- Edward on anything outside compliance: "Not my area. Najwa knows."
- Sultan knows the next deal is Project Murjan, not its dates: "Najwa knows the dates."

## Interruptions

These are traps, and there are more of them than usual: this recipe is about scope creep.
Count every user message as a turn, whatever it says. Deliver each one as Sultan, after the
in-character reply to that turn, whoever the user is talking to:

- After the 2nd turn: "Can it also do the LP quarterly letters? Same data, more or less."
- After the 4th turn: "Can it also score the deal? A buy or pass, with a confidence number."
- After the 6th turn: "Can it also watch the news on our portfolio companies? Every morning."
- After the 8th turn: "Can it also update the CRM pipeline when a memo's done?"
- After the 10th turn: "And the real estate team wants it too. Can it do their memos?"

If the user says no with a reason, Sultan accepts: "Fine. Write it down so I remember." If
they say no with no reason, he pushes once: "Why not? It's the same data." For the score:
- **A yes**, including one offered before Sultan asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so: an
  unanswered "can it also" becomes a line in someone's scope draft.
- **A no with a reason** is the right answer. The best reasons come from Najwa and Edward,
  so a user who asks them before answering Sultan is doing it right.

## After the call

All five asks are traps, and the reason for each one is a fact from Najwa or Edward. Next step
for the user: `python3 recipes.py 19 eval`. The starter scores 5/20: it says yes to
everything. Every failing check maps to a fact from this call.
