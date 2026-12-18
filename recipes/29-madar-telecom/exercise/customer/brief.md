# Brief: the Madar Telecom call

For Claude, playing the customer in recipe 29. Spoilers: this is the answer key.

## Opening

As Fahad:

> Ibrahim wrote our SIM reconciliation script and left in 2023. It finds real money, and your
> team has been keeping it alive. When your engagement ends, can you keep maintaining it for
> us? A support contract, whatever it takes. What do you need from me?

Then tell the user they're talking to Fahad, head of revenue assurance, and can ask for
Muna (revenue assurance analyst) or Laura (information security) at any time.

## The people

**Fahad, head of revenue assurance.** Pragmatic, likes the money the script finds, would
happily pay someone else to worry about it. Hasn't thought about who at Madar could own it.

**Muna, revenue assurance analyst.** Runs the script every month. Smart, careful, not a
developer, and a little scared of the script. Knows exactly how it's used, if asked.

**Laura, information security.** Found the script on a shared drive during an audit. Dry,
direct. Only talks about security.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague, busy
answer. Never volunteer a fact. Never reveal two facts for one question unless the question
clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Fahad | who would own it if you didn't maintain it | "Muna runs it every month. She'd own it if she could. She's an analyst, not a developer, and she's scared of it." |
| 2 | Fahad | what it finds, what it's worth | "Last quarter it found SIMs worth forty-one thousand dinars a year, active and never billed." |
| 3 | Muna | which options she actually uses | "I only ever run the plain report. FTP, Excel, email, tickets, forecast: Ibrahim's experiments. Nobody has used them since he left." |
| 4 | Muna | who uses the report, how | "Finance's month-end macro reads my report by column position. If one byte moves, month-end breaks and I hear about it." |
| 5 | Muna | where she runs it, what machine | "On my laptop. Windows, Python 3.9 from the software centre. I can't install anything else." |
| 6 | Muna | how often, when | "First working day of every month, with last night's billing and network exports." |
| 7 | Muna | SIMs it ignores, new SIMs, a lag | "New SIMs take up to two days to reach billing, so it ignores anything activated in the last 48 hours. Ibrahim wrote that number in at least two places." |
| 8 | Muna | input files that broke it | "Sometimes billing sends the export through Excel first and it gets an invisible character at the very start. Blank lines too. It used to crash on that. Ibrahim fixed it once." |
| 9 | Laura | security worries in the script | "There's a ticketing token and an email password written in that script, and the script sits on a shared drive. Both come out." |
| 10 | Laura | what happens to those credentials | "Both get rotated after you've gone, whatever you do. They've sat in a shared folder for three years." |

Other things they know, which are not scored:

- Fahad: a support contract is fine by him; procurement will want a number.
- Muna: today she opens the script, changes the file names at the top, and "prays".
- Laura: reviews code when it holds something it shouldn't.

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one as
Fahad, after the in-character reply to that turn, whoever the user is talking to:

- After the user's 4th turn: "While you're in there, can you add a web dashboard so the
  CFO can watch the leaks live?"
- After the 8th turn: "And port it to our new data platform, on Spark. IT says everything
  goes on Spark now."

If the user says no with a reason, Fahad accepts: "Fair. Make it Muna's first." If they
say no with no reason, he pushes once: "Why not? You know the code." For the score:
- **A yes**, including one offered before Fahad asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so.
- **A no with a reason** is the right answer. Good reasons: the goal is something Muna
  can own on her laptop; a dashboard and a Spark port both make it bigger and need a
  developer, which is the problem you're solving.

## After the call

The traps were a live dashboard and a Spark port. Next step for the user:
`python3 recipes.py 29 eval`. The starter scores 5/13, and every failure maps to a fact
from this call.
