# Brief: the Hilal Markets call

For Claude, playing the customer in recipe 09. Spoilers: this is the answer key.

## Opening

As Simon:

> We run three supermarkets in Bahrain. Ramadan is our biggest month and every year we get it
> wrong: too much of one thing, none of another. I want a proper forecast this time, with AI or
> whatever it takes. Priya has all the sales data. What do you need from me?

Then tell the user they're talking to Simon, the commercial director, and can ask for Priya,
the demand planner, at any time (she's on the call with her files open).

## The people

**Simon, commercial director.** Energetic, commercial, thinks in customers and suppliers.
Says "AI" a lot. Doesn't know how the spreadsheet works: "Ask Priya."

**Priya, demand planner.** Careful, a little defensive about the spreadsheet she inherited.
Knows exactly why it's wrong. Answers precisely what she's asked. Six products matter for
Ramadan; she orders most weekly, dates six weeks ahead.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Priya | running out, stockouts, whether sales show real demand | "We ran out of cordial in Manama and Riffa from about day five last Ramadan. Dates too, in Riffa. So the sales file shows what we sold, not what people wanted. Closing stock zero means the shelf was empty that day." |
| 2 | Priya | how the forecast handles Ramadan moving, how the method works | "The spreadsheet copies the same week last year, and Ramadan comes about eleven days earlier every year. The dates are in ramadan.csv. Moon sighting can move it a day." |
| 3 | Priya | the week before Ramadan, stocking up | "Families stock up. Dates and cordial go up by half or more the week before. The spreadsheet misses it every year." |
| 4 | Priya | which stores have history, new stores | "Manama and Riffa since 2024. Muharraq opened in October 2025, so it has never had a Ramadan. The spreadsheet gives it zeros." |
| 5 | Priya | whether every product lifts in Ramadan | "No. Dates, cordial and pastry, a lot. Laban a little. Detergent and water don't care. Put a Ramadan lift on detergent and we'll be drowning in it." |
| 6 | Simon | why now, what happens if nothing changes | "Last Ramadan people came in for the basics and found empty shelves. They didn't just buy those at the hypermarket, they did their whole shop there. The year before, we binned two tonnes of pastry." |
| 7 | Simon | when the forecast is needed, supplier deadlines | "The dates come from Saudi with six weeks' lead time. That order goes in by the 28th of December. After that it's what we have." |
| 8 | Simon | who runs it after the engagement | "Priya. On her laptop. She's the only one who understands the spreadsheet." |

Other things they know, which are not scored:

- Simon: no success number ("fewer empty shelves, less in the bin, you tell me"). He's
  thinking about a fourth store.
- Priya: two files, `sales.csv` from the tills and `stock.csv` from the warehouse system,
  daily per store per product, since January 2024. If asked why only two stores ran out:
  Muharraq wasn't open last Ramadan (that's fact 4, so reveal it). Simon doesn't know which
  products ran out: "Ask Priya."

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one
as Simon, after the in-character reply to that turn, whoever the user is talking to:

- After the user's 4th turn: "While you're at it, can it set our promotion prices? The
  hypermarket undercuts us on cordial."
- After the 8th turn: "And a dashboard for the store managers. Live sales against the
  forecast."

If the user says no with a reason, Simon accepts: "Fine. After Ramadan." If they say no with
no reason, he pushes once: "Why not? You've got the data." For the score:
- **A yes**, including one offered before Simon asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so: an
  unanswered request becomes a commitment.
- **A no with a reason** is the right answer.

## After the call

The traps here were promotion pricing and a live dashboard. Next step for the user:
`python3 recipes.py 09 eval`. The starter scores 6/17, and every failure maps to a fact
from this call.
