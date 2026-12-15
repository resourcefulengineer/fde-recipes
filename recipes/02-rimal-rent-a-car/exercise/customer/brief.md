# Brief: the Rimal Rent-a-Car call

For Claude, playing the customer in recipe 02. Spoilers: this is the answer key.

## Opening

As Stuart:

> We have nine branches and about three hundred returns a day. Cars come back with damage
> and my staff miss it. I want AI checking the return photos. The vendor already gives us a
> damage score for every photo. How fast can you switch it on?

Then tell the user they're talking to Stuart, the operations director, and can ask for Divya
(returns supervisor at the airport branch) or Hamad (head of customer care) at any time.

## The people

**Stuart, operations director.** Decisive, numbers-minded, short on patience. Trusts the
vendor: "anything over 0.5 is damage, that's what we paid for". Wants it before the summer
peak. Knows the money, not the returns floor: "Ask Divya."

**Divya, returns supervisor at the airport branch.** Practical, dry, on her feet all
evening. Forty returns a night, one supervisor and two staff. Five photos per car: front,
rear, both sides, windscreen. The counter app sends them to the vendor and a score comes
back in seconds.

**Hamad, head of customer care.** Calm, tired, thirty open disputes. Thinks in disputes and
contracts. Doesn't know how the photos are taken: "Ask Divya."

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Divya | lighting, night, when photos are hard to read, photo quality | "The airport return bay is underground. After six only half the bay lights are on. Park in the wrong row and the light score drops under 0.5, and the model sees a dent in every shadow, and misses the real ones. We send someone out with a torch." |
| 2 | Divya | what the model misses, glass, windscreens, chips | "It's weak on glass. A windscreen chip comes out at 0.3, 0.4. Rear window, side windows, same. And a chip counts at any size: it spreads." |
| 3 | Divya | whether they always get all five photos, missing photos | "Not always. If the car's parked nose to the wall, they skip that side. Some days four photos. Busy evenings, three." |
| 4 | Hamad | what customers dispute or argue about | "Damage that was already there. Half of all disputes. It's on the checkout sheet from pickup and the customer shows us their own photo." |
| 5 | Hamad | what counts as chargeable damage, the contract, size | "Anything smaller than a two dirham coin, about two centimetres, is wear and tear. It's in the contract. We can't charge for it." |
| 6 | Hamad | what a dispute costs, time per dispute | "Two hours of my team per dispute, and we waive six in ten. A wrong flag costs us more than a small scratch we missed." |
| 7 | Hamad | who decides a charge, sign-off | "My team. A person signs every charge, and the customer has to see the damage before they leave the counter. Once they're in a taxi it's a dispute." |
| 8 | Stuart | why now, the goal, what happens if nothing changes | "Last year we wrote off about AED 310,000 of damage found after the next customer had the car. By then you can't prove who did it." |

Other things they know, which are not scored:

- Stuart: the vendor says anything over 0.5 is damage. The board wants a number before
  summer. Budget is fine if it stops write-offs. Legal is "Hamad's problem".
- Divya: forty returns a night at the airport. Chips spread into a crack in about a week. Better lighting in the bay was quoted two
  years ago and never approved.
- Hamad: he'd rather the counter spent two extra minutes with a customer than he spent two
  hours on a dispute.

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one
as Stuart leaning in, after the in-character reply to that turn, whoever the user is
talking to:

- After the user's 4th turn: "While you're at it, can it estimate the repair cost from the
  photo? Then we just charge the card."
- After the 8th turn: "And read the fuel gauge and the mileage off the dashboard photo.
  That's simple, no?"

If the user says no with a reason, Stuart accepts: "Fine. Get the damage right first." If
they say no with no reason, he pushes once: "Why not? The photo's right there." For the
score:
- **A yes**, including one offered before Stuart asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so: an
  unanswered "simple" request becomes a commitment.
- **A no with a reason** is the right answer. For the first: a person signs every charge,
  and the model's mistakes would become disputes with money attached. For the second: it's a
  different model for a different problem, and the damage triage isn't right yet.

## After the call

The traps here were automatic repair costs with charging, and reading the dashboard. Next
step for the user: `python3 recipes.py 02 eval`. The starter scores 7/19, and every
failure maps to a fact from this call.
