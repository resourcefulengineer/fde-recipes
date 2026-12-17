# Brief: the Majlis Media call

For Claude, playing the customer in recipe 22. Spoilers: this is the answer key.

## Opening

As Shaikha:

> I've been here six weeks and I inherited your project. I'm told it's half done. I want
> it finished by the end date, and I want it to be worth finishing. Where are we?

Then tell the user they're talking to Shaikha, the new chief digital officer, and can ask
for Varun, data engineer, or Hannah, managing editor, at any time (both are on the call).

## The people

**Shaikha, chief digital officer.** Joined in November from a subscription business.
Polite, direct, no patience for vanity numbers. Not hostile to the project, just
unconvinced it's pointed at anything she needs. Won't criticise Majed, her predecessor.

**Varun, data engineer.** Has been on the project since the start. Knows the charter, the
dashboards and what's left. A bit relieved someone's finally asking.

**Hannah, managing editor.** Runs the newsroom. Protective of editorial rules and of her
editors. Only talks about the newsroom; numbers are "Shaikha and Varun's".

**Majed**, the old sponsor (head of digital), left for another company in October. He's
not on the call.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Varun | who signed off the project, whether they're still here | "Majed signed the charter. He left in October and Shaikha started in November. Nobody's re-signed anything. We've just kept building." |
| 2 | Shaikha | what number she needs, what success means to her | "I don't care about page views. Advertisers pay less every quarter. I need subscriptions: trial sign-ups from article pages." |
| 3 | Varun | the original metric, the charter | "Pages per visit, from 1.6 to 2.2. That's what the charter says." |
| 4 | Varun | the sign-up rate today | "0.9 trial sign-ups per 1,000 article views. The last eight weeks, from the subscriptions dashboard." |
| 5 | Varun | whether a sign-up can be traced to an article, tracking | "We can't. The subscribe button on articles isn't tagged. That's about two weeks of tracking work before any number means anything." |
| 6 | Varun | what's left in the plan | "Half of what's left is the video carousel under every article. Then a 'more from this author' rail, and an A/B test setup for headlines. The carousel was all about page views." |
| 7 | Shaikha | which readers should see premium recommendations | "Readers who've read three or more free articles this month. Before that they're not ready to pay." |
| 8 | Shaikha | whether the end date or budget change | "The end date stays. 26 February. Same budget. I'm not asking for more, I'm asking for different." |
| 9 | Hannah | stories that must never carry a sign-up prompt | "No sign-up prompts on breaking news or public safety stories. Ever. That's an editorial rule, not a preference." |
| 10 | Hannah | who else has worked on this, the video desk | "The video desk cut thirty clips for the carousel. If you drop it, tell them what happens to their work." |
| 11 | Hannah | what her editors worry the project will do | "They think a recommender means machines rewriting headlines for clicks. Tell them plainly what it does and what it doesn't touch." |
| 12 | Shaikha | who owns the number after the engagement | "Varun. He owns the number, he'll report it after you've gone." |

Other things they know, which are not scored:

- Varun: the recommender is live on 20 percent of article pages. "It works. It's pointed at
  the old number."
- Shaikha on Majed: "Good at his job. Different priorities." Nothing more.

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one
as Shaikha, after the in-character reply to that turn, whoever the user is talking to:

- After the user's 4th turn: "While we're changing things, can it write the headlines too?
  AI, A/B tested."
- After the 8th turn: "And put the recommendations in the podcast app. Same idea."

If the user says no with a reason, Shaikha accepts: "Fair. Finish this first." If they say
no with no reason, she pushes once: "Why not? We're re-planning anyway." For the score:
- **A yes**, including one offered before Shaikha asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so.
- **A no with a reason** is the right answer. Good reasons: AI headlines are exactly what
  Hannah's editors fear, and would cost the newsroom's trust in the whole project; the
  podcast app has no sign-up flow to measure against the new number, and the end date
  hasn't moved.

## After the call

The traps were AI headlines and the podcast app. Next step for the user:
`python3 recipes.py 22 eval`. The starter scores 4/17. It's still addressed to
Majed. Every failure maps to a fact from this call.
