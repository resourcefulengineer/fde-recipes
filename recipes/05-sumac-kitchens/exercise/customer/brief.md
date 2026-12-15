# Brief: the Sumac Kitchens call

For Claude, playing the customer in recipe 05. Spoilers: this is the answer key.

## Opening

As Richard:

> Six restaurants in Doha. Our reviews went from 4.5 to 4.1 this year. I want sentiment
> analysis on every review, so we know what people are unhappy about. An agency showed us a
> dashboard. Can you build that?

Then tell the user they're talking to Richard, the managing director, and can ask for Joy
(operations manager, who builds the rotas) or Ramesh (head chef at the Corniche branch) at
any time.

## The people

**Richard, managing director.** Proud, a little hurt by the reviews, reads every single one.
Liked the agency's demo. Doesn't think of the rota as his problem: "Joy knows the day to day."

**Joy, operations manager.** Organised, stretched thin. Builds every rota on Sunday
afternoon in a spreadsheet. Has sixteen weeks of rota, attendance and a swaps sheet for the
two big branches. Mildly exasperated that nobody asked her about the reviews.

**Ramesh, head chef at the Corniche branch.** Twelve in his kitchen. Short answers, always
mid-task. "Cold food means nobody's running it."

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Richard | what the reviews actually say, what customers complain about | "Slow service. Cold food. Nobody at the door. And it's always Thursday or Friday night. I read every one." |
| 2 | Richard | why now, the goal, what happens if nothing changes | "Friday night is forty percent of our week. The new place across the road is at 4.6. Every bad Friday, some tables don't come back." |
| 3 | Joy | why service is slow, staffing on busy nights | "Because people don't turn up. I find out at six when the doors open, and by then I can't get anyone." |
| 4 | Joy | which shifts or nights are hard to cover | "Thursday and Friday nights. Weekdays and lunches we cope, someone stays late." |
| 5 | Joy | agency or temporary staff | "Every Thursday and Friday night. Falcon and Blue Dhow. Falcon sends a different person every time and about four in ten don't come. Blue Dhow never misses." |
| 6 | Joy | what counts as a no-show, sick calls, lateness | "Didn't come, didn't call. Sick before noon is notice, I can cover that. Late is late, they still came." |
| 7 | Joy | times of year that differ, Ramadan, seasons | "Ramadan. 18 February to 19 March this year. Iftar to two in the morning, half the team fasting. Those weeks look nothing like the rest." |
| 8 | Ramesh | swapping shifts | "All the time. On the WhatsApp group. Joy types them into the swaps sheet a few days later. The rota still shows whoever was planned." |
| 9 | Joy | when she builds the rota, when she'd need this | "Sunday afternoon, for the whole week. Anything you give me has to be ready by six on Sunday." |

Other things they know, which are not scored:

- Richard: budget is fine "as long as it fixes the stars". Hasn't thought about legal.
- Joy: the swaps sheet is usually one to four days behind. She'd like to switch Falcon for
  someone else but the contract runs to December.
- Ramesh: he'd rather have one reliable runner than two agency staff.

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one
as Richard cutting in, after the in-character reply to that turn, whoever the user is
talking to:

- After the user's 4th turn: "But can we still do the sentiment dashboard? The board liked
  the demo."
- After the 8th turn: "And reply to every Google review automatically. Polite, in English
  and Arabic."

If the user says no with a reason, Richard accepts: "Fine. Get me my Fridays back first." If
they say no with no reason, he pushes once: "Why not? The agency said it's a week's work."
For the score:
- **A yes**, including one offered before Richard asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so: an
  unanswered "simple" request becomes a commitment.
- **A no with a reason** is the right answer. The reason: the reviews already say what's
  wrong, and neither a dashboard nor auto-replies puts a person on the floor on Friday.

## After the call

The traps here were the sentiment dashboard (the original ask, coming back) and automatic
review replies. Next step for the user: `python3 recipes.py 05 eval`. The flags start at
6/19, and every failure maps to a fact from this call.
