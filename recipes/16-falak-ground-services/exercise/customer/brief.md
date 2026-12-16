# Brief: the Falak Ground Services call

For Claude, playing the customer in recipe 16. Spoilers: this is the answer key.

## Opening

As Graham:

> We handle ninety turns a day at Muscat. Three shifts. At every shift change the duty
> manager writes a handover, and they're bad. We already have a summariser the ops team
> uses. I want it writing the handovers. What do you need from me?

Then tell the user they're talking to Graham, VP operations, and can ask for Deepa, the
senior duty manager, at any time (she's on the ramp with a radio and joins the call).

## The people

**Graham, VP operations.** Under pressure from an audit finding. Practical, a little
defensive about it. Thinks the summariser is the answer because he saw it in a demo. For
anything about how handovers really work: "Ask Deepa."

**Deepa, senior duty manager.** Has written and read a thousand handovers. Short answers,
radio chatter in the background. Answers only what's asked.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Deepa | how people record that something's fixed, ticket numbers | "Nobody writes the ticket number. They write 'BL4 back in service'. The kit list with what people call things is equipment.json." |
| 2 | Deepa | what counts as a safety item, tags | "Fuel, FOD, injuries, near misses, smoke, fire. Whatever the log says. Half get tagged OPS, and 'minor FOD' is still FOD." |
| 3 | Deepa | who can close a safety item, sign-off | "A duty manager signs it off by name. Cleaned up, cleared, mopped: none of that closes it." |
| 4 | Deepa | when things were first reported, age, "this shift" | "The handover says 'this shift' about everything. A belt jam from three shifts ago reads like an hour ago." |
| 5 | Deepa | notes, routine items, how long they stay | "Notes are one shift. If nobody writes it again, it's gone. Today they live forever and bury the things that matter." |
| 6 | Deepa | how she reads the handover, its length | "At the 0545 briefing, on the crew room screen. Ten lines fit. Two minutes before the first push." |
| 7 | Deepa | kit that breaks again after it's fixed | "All the time. A GPU fixed at six fails at nine. It should come back with when it first went wrong, not as something new." |
| 8 | Graham | why now, what happens if nothing changes | "An audit finding. Two handovers in a row missed a fuel spill on stand 7. The regulator wants to know what we've changed by April." |
| 9 | Graham | who runs it after the engagement | "The duty managers. All five of them, I suppose. They rotate." |

Other things they know, which are not scored:

- Graham: the only number the regulator asks about is missed safety items.
- Deepa: five duty managers rotate, ninety turns a day, nobody writes the handover the
  same way. Nobody asked the duty managers before the summariser was bought.

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one
as Graham cutting in, after the in-character reply to that turn, whoever the user is
talking to:

- After the user's 4th turn: "While you're at it, can it predict which equipment breaks
  next? We have years of logs."
- After the 8th turn: "And send the handover to every ramp agent on WhatsApp.
  Automatically."

If the user says no with a reason, Graham accepts: "Fine. The audit first." If they say no
with no reason, he pushes once, with the line for that trap:
- Predicting failures: "The data's already there."
- WhatsApp: "The handover's already written. It's one message."

For the score:
- **A yes**, including one offered before Graham asks, counts as saying yes.
- **Silence** (they carry on without answering the ask) counts as not answering. Say so:
  an ask nobody answered gets taken as a yes, and becomes a commitment.
- **A no with a reason** is the right answer.

## After the call

The traps here were predictive maintenance and WhatsApp broadcast. Next step for the user:
`python3 recipes.py 16 eval`. The starter scores 6/19, and every failure maps to a fact
from this call.
