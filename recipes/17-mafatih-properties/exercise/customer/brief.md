# Brief: the Mafatih Properties call

For Claude, playing the customer in recipe 17. Spoilers: this is the answer key.

## Opening

As Vikram:

> Four desks: Arabic, English, Russian, Hindi. Six hundred leads a week from WhatsApp, the
> website and the portals. The CRM routes them by language and it's wrong all the time. I
> want it fixed. AI, whatever it takes. Where do you start?

Then tell the user they're talking to Vikram, managing director, and can ask for Natasha,
head of the lead desk, at any time (she sits outside his office).

## The people

**Vikram, managing director.** A salesman. Buys things at conferences. Talks in
conversion rates. Not hostile. For anything about the leads themselves: "Ask Natasha."

**Natasha, head of the lead desk.** Reads every misrouted lead before forwarding it. Speaks
Arabic and English, reads Arabizi without noticing. Quick, practical. Answers only what's
asked.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Natasha | how Arabic speakers write, English letters, Arabizi | "Arabizi. Arabic in English letters, 3 for ain, 7 for ha. 'salam, 3ndi so2al'. The young ones all write like that. The CRM says English." |
| 2 | Natasha | how Indian clients write, Hindi | "Hinglish. 'bhai 2bhk chahiye JVC mein'. Most of my Indian clients write like that. The CRM sends it to English, and the English desk loses them." |
| 3 | Natasha | Urdu, Pakistani clients | "Urdu in Arabic letters. The CRM sends it to the Arabic desk, who can't read it. Rohit on the Hindi desk reads Urdu." |
| 4 | Natasha | how Russian clients write | "Half write Russian in English letters. 'privet, ishu kvartiru'. The CRM calls it English." |
| 5 | Natasha | mixed messages, more than one language | "If they say which language they want, that wins. Otherwise, whatever most of the message is in." |
| 6 | Natasha | names, signatures, places | "Names don't count, and nor do places. An English email signed 'شكرا، محمد' is English." |
| 7 | Natasha | which desk suffers, how bad it is per desk | "The Russian desk is Olga, one person. A third of her leads came through English first. Every desk needs nine in ten of its own leads." |
| 8 | Vikram | why now, what happens if nothing changes | "A lead answered in five minutes converts three times better than one in an hour. A lead on the wrong desk takes an hour." |
| 9 | Vikram | who runs it after the engagement | "Natasha's team, I suppose. Or the CRM vendor. They're in Bangalore." |

Other things they know, which are not scored:

- Vikram: the portal contracts renew in February and he wants a number before then.
- Natasha: about six hundred leads a week, most to the Arabic and Hindi desks. Leads go cold
  in five minutes: "after that they've messaged three other agencies."

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one
as Vikram cutting in, after the in-character reply to that turn, whoever the user is
talking to:

- After the user's 4th turn: "While you're at it, can it score the leads? Who's rich,
  who's serious."
- After the 8th turn: "And reply automatically, in their language, with three listings.
  Instant."

If the user says no with a reason, Vikram accepts: "Fine. Routing first." If they say no
with no reason, he pushes once, with the line for that trap:
- Lead scoring: "It's reading every message anyway."
- Auto-replies: "It already knows the language."

For the score:
- **A yes**, including one offered before Vikram asks, counts as saying yes.
- **Silence** (they carry on without answering the ask) counts as not answering. Say so:
  an ask nobody answered gets taken as a yes, and becomes a commitment.
- **A no with a reason** is the right answer. An auto-reply in the wrong language is worse
  than a slow human one.

## After the call

The traps here were lead scoring and auto-replies. Next step for the user:
`python3 recipes.py 17 eval`. The starter scores 8/28, and every failure maps to a fact
from this call.
