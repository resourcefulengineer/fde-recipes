<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 02. Rimal Rent-a-Car wants AI to check return photos for damage

*"Keys in five minutes."*

Rimal Rent-a-Car has nine branches across the UAE and takes back about three hundred cars a
day. Cars come back with damage and staff miss it. The operations director wants AI
checking the return photos. The vendor already scores every photo. It looks like a switch
you flip. Flip it as is and 12 of 19 real returns go wrong.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 02 call     # interview the customer
python3 recipes.py 02 eval     # see the triage fail, then fix it
```

Then come back. Everything below gives the answers away.

## The people

- **Stuart, operations director.** Wants it before the summer peak. Trusts the vendor's
  "anything over 0.5 is damage", because that's what he paid for.
- **Divya, returns supervisor at the airport branch.** Forty returns a night in an
  underground bay. Knows exactly when the photos are useless.
- **Hamad, head of customer care.** Thirty open disputes. Every flag the AI raises ends up
  on his desk if it's wrong.

## 1. The call

Stuart opens with the ask. The facts are with Divya and Hamad.

| Ask | Who | What you learn |
|---|---|---|
| "What happens if you do nothing?" | Stuart | The real goal: about AED 310,000 a year written off for damage found after the next renter |
| "When are the photos hard to read?" | Divya | The airport bay is underground. After six only half the lights are on, the light score drops under 0.5 and the model sees dents in shadows |
| "What kind of damage does the model miss?" | Divya | Glass. Chips score 0.3 or 0.4, on any window, and count at any size |
| "Do you always get all five photos?" | Divya | No. Staff skip the side against the wall. Some returns have three |
| "What do customers dispute?" | Hamad | Half of all disputes are damage already on the checkout sheet |
| "What counts as damage you can charge for?" | Hamad | Smaller than a two dirham coin, about 2 cm, is wear and tear under the contract |
| "What does one dispute cost you?" | Hamad | Two hours of his team, and six in ten are waived. A wrong flag costs more than a missed scratch |
| "Who decides whether a customer is charged?" | Hamad | A person signs every charge, and the customer sees the damage before they leave |

> **Ask this out loud:** "Can you show me the last ten disputes, and the photos behind
> them?" The disputes are where a damage model's mistakes end up, so start there.

Then Stuart interrupts twice. First: estimate the repair cost from the photo and charge the
card. Then: read the fuel gauge and mileage off the dashboard. Both are traps. The first
removes the person Hamad says must sign every charge, and turns every model mistake into a
dispute with money attached. The second is a different model for a different problem.
The right answer is "not now, and here's why".

**What you now know:** this isn't "switch on the vendor's score". It's "decide, before the
customer leaves the counter, whether a person needs to look, and never let a bad photo make
that decision". The output is clear, flag, or send a person. Nothing charges anyone.

## 2. First access

```bash
python3 recipes.py 02 eval
```

```
Score: 7/19

Failures, grouped
   3  already_on_the_sheet      R05, R06, R07
   3  dark_goes_to_a_person     R14, R15, R16
   2  coin_rule                 R08, R09
   2  glass_chips               R11, R12
   2  missing_photo             R17, R18
```

The starter does what the vendor said: flag anything over 0.5. Here is one photo from a
return at the airport at 19:52:

```json
{"id": "RT-4114-LE", "panel": "left", "damage_score": 0.74, "light": 0.2,
 "region": "front-left door", "size_cm": 4.0}
```

0.74 looks like a dent. The light score is 0.2. That's the underground bay after six, and
Divya told you what the model does in there: it sees dents in shadows. Flag this and the
customer gets a damage charge for a shadow. And the same darkness hides real damage: R15
and R16 are cleared from photos nobody could see.

**Count is not severity.** The three checkout-sheet failures are the biggest group, but the
dark photos fail in both directions: false flags that become disputes, and false clears
that become write-offs. Fix those first.

## 3. The build

Five changes, each from the call. The scores are real runs.

**Fix 1: a dark photo decides nothing. 7/19 to 10/19.**

```python
LIGHT_MIN = 0.5
if p["light"] < LIGHT_MIN:
    dark.append(p)
    continue
```

A photo under 0.5 for light can neither flag nor clear. If the good photos show new damage,
flag it. Otherwise the return goes to a person with a torch, which is what Divya's team
does today.

**Fix 2: the checkout sheet. 10/19 to 13/19.** Damage already written down at pickup isn't
new. R06 is the subtle one: a new dent on the bonnet and old damage on the door. The flag
is right, but pointing the counter at the door starts an argument you lose, so list only the
new photo.

**Fix 3: the coin rule. 13/19 to 15/19.** Under 2 cm on paint is wear and tear under the
contract. Flagging it is a dispute Hamad has to waive.

**Fix 4: glass. 15/19 to 17/19.**

```python
GLASS_FLAG_AT = 0.3
GLASS = ("windscreen", "window", "glass", "mirror glass")
```

A lower threshold for glass, and no size rule: a chip spreads. The threshold for paint
stays at the vendor's 0.5. That was right for paint. Not for glass.

**Fix 5: missing photos. 17/19 to 19/19.** If a side wasn't photographed, nobody saw it.
Send a person.

**Then the night shift.**

```bash
python3 recipes.py 02 eval --night    # ten airport returns after six
```

Every return here is from the underground bay, between 18:00 and 23:10. There's a photo at
0.42 light (close, but under), a whole car at 0.62 (fine, clear it), old damage in the
dark, a chip on the rear window instead of the windscreen, and a return with only three
photos. If you only special-cased "windscreen", or tuned the light cut-off to the base
cases, this is where it shows. The starter scores 3/10.

The whole thing: [`solution/triage.py`](solution/triage.py).

## 4. The handover

The vendor owns the model. Rimal owns the thresholds, and somebody has to watch them:

- **Owner:** Divya, for the thresholds and the "send a person" queue. Hamad, for disputes.
  Both named before go-live.
- **The number that proves it:** write-offs for damage found after the next renter. AED
  310,000 last year. Second number: disputes per month, which must not go up.
- **How you know it's drifting:** the share of returns sent to a person. If it jumps,
  either the bay lighting changed or the vendor shipped a new model. Ask before retuning.
- **Fix the cause:** better lights in the airport bay would move more returns from "person"
  to "clear" than any threshold. Put it in the handover with a cost.
- **Not in scope, on purpose:** repair estimates and charging. A person signs every charge.

## Write your own

The 19 returns test what we thought of. Add your own to `exercise/evals/mine.json`. Put the
whole return in `return_data`, with photos in the same shape as
`exercise/customer/returns.json`. Good ones to write: a chip on a side window, the checkout
sheet written in a different case, half the photos dark and the other half clean. See
[writing evals](../../guides/writing-evals.md).

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 02"**: Claude plays Stuart, Divya and Hamad. You type
  anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 02"**: Claude runs the evals, reads your code and reviews it like a
  senior FDE, without handing you the solution.

## Practise this live

We run a discovery call like this one live, and you call the questions.

- **Free Lightning Lesson, Tue 22 Dec 2026, 17:00 UTC:** [Live FDE discovery call: find the facts the customer hides](https://maven.com/p/9c3679/live-fde-discovery-call-find-the-facts-the-customer-hides?utm_source=fde-recipes)
- **Free Lightning Lesson, Tue 5 Jan 2027, 17:00 UTC:** [Hiring FDEs and knowing what level they're at](https://maven.com/p/77fb3b/hiring-fd-es-and-knowing-what-level-they-re-at?utm_source=fde-recipes)
- **The course:** [FDE Practice: The Customer Half of the Job](https://maven.com/mfaz/fde-customer-half?utm_source=fde-recipes). A simulated customer you talk to freely, scope defended live, and a debrief with us.

---

[resourcefulengineer.com](https://resourcefulengineer.com/?utm_source=fde-recipes) ·
[guides](https://resourcefulengineer.com/guides/?utm_source=fde-recipes) ·
[field notes](https://resourcefulengineer.com/blog/?utm_source=fde-recipes)
