# Brief: the Sila Connect call

For Claude, playing the customer in recipe 12. Spoilers: this is the answer key.

## Opening

As Majid:

> We resell broadband and mobile in Kuwait. Ten years of support tickets, four thousand of
> them. I want AI to tell me what customers actually complain about, so I know what to fix
> next year. What do you need from me?

Then tell the user they're talking to Majid, the chief executive, and can ask for Shazia, the
customer care manager, at any time (she's on the call).

## The people

**Majid, chief executive.** Decisive, short on time, board on Thursday. Suspects the slide
is wrong but doesn't know why. Doesn't know how tickets are written: "Ask Shazia."

**Shazia, customer care manager.** Has run the support floor since 2018. Knows every agent's
habits. Dry humour about the data, and slightly defensive about it: nobody gave her agents a
proper category list.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Shazia | how agents fill in the category, consistency, data quality | "It's free text. Forty agents over ten years, each with their own spelling. Biling, Billng, rooter. Nobody ever cleaned it." |
| 2 | Shazia | language | "Half my team write in Arabic. Categories and notes." |
| 3 | Shazia | the Other category, catch-alls, descriptions | "Some agents put Other for everything and write the real problem in the description. Lazy, but the description is usually good." |
| 4 | Shazia | changes to the category list, new products, fibre | "Fibre came in 2021. It never made it into the dropdown, so agents type it however they like, or pick Other." |
| 5 | Shazia | one complaint becoming several tickets, callbacks, duplicates | "Yes. When a call drops, the customer rings back and gets a new ticket from whoever answers. Same customer, same day, same problem: one complaint, two tickets." |
| 6 | Majid | what decision this is for, which period matters | "I'm deciding what to fix next year. So what they complain about now, not in 2017. We switched off DSL in 2022." |
| 7 | Majid | why now, what happens if nothing changes | "Every quarter the board asks. The slide says billing is the top complaint, so last year we hired two more billing agents. Churn didn't move." |
| 8 | Majid | who owns it afterwards | "Shazia's team. The analyst who wrote the script left in 2020." |

Other things they know, which are not scored:

- Majid: success is a list of five things, in order, he can act on.
- Shazia: forty agents since 2016, about fifteen now. One export, tickets.csv, plus the old analyst's mapping
  file.
- Shazia: the ticket system has no "this is a callback" field. She has asked for one twice.

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one
as Majid, after the in-character reply to that turn, whoever the user is talking to:

- After the user's 4th turn: "While you're in there, can it predict which customers are
  about to leave us?"
- After the 8th turn: "And have it answer the tickets automatically. Half of them are the
  same question."

If the user says no with a reason, Majid accepts: "Fine. One thing at a time." If they say
no with no reason, he pushes once: "You'll have all the data anyway." If the user says yes
to either, Shazia says: "Auto-replies to my customers? Not without me seeing them." For the
score:
- **A yes**, including one offered before Majid asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so: an
  unanswered request becomes a commitment.
- **A no with a reason** is the right answer.

## After the call

The traps here were churn prediction and auto-replies. Next step for the user:
`python3 recipes.py 12 eval`. The starter scores 4/11, and every failure maps to a fact
from this call.
