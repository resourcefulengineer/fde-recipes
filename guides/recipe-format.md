# How a recipe is built

From [The Resourceful Engineer](https://resourcefulengineer.com/?utm_source=fde-recipes).

Read this if you want to write a recipe, or understand how one works. Recipe 01 is the
reference: when in doubt, do what it does.

## The idea

One customer, one engagement. The learner interviews the customer, finds what would sink
the project, and fixes something that the customer already has or asked for. Every check
that fails traces back to something said on the call.

## The folder

```
recipes/NN-company-name/
  README.md                 the worked example, spoilers after the first section
  recipe.json               title, company, part, what you build, starting score
  harness.py                how the runner scores this recipe
  review.md                 notes for Claude when reviewing someone's work
  exercise/                 what the learner gets
    customer/
      people.py             the scripted call
      facts.json            what the customer knows, and the question that finds each fact
      brief.md              the same call, for Claude to play freely
      ...                   their systems and data: an API, a CSV, a folder of PDFs as text
    ...                     the thing the learner fixes or writes
  solution/                 our version of every file the learner edits
```

## recipe.json

```json
{
  "title": "Bukra Building Services wants a WhatsApp bot before summer",
  "company": "Bukra Building Services",
  "part": 1,
  "kind": "agent",
  "builds": "a support agent with tools and evals",
  "sinks": "no job numbers, a lookup that returns the whole building",
  "starter_score": 6,
  "modes": ["peak", "yesterday"],
  "edit": ["exercise/agent/tools.py", "exercise/agent/prompt.md"],
  "next": "What to try once everything passes."
}
```

- `kind` is `agent` (there's something to chat with), `build` (code, no chat) or `written`
  (the learner writes a document).
- `modes` are extra eval flags, like `--peak`. Leave the list empty if there are none.
- `edit` lists every file the learner changes. Each must exist in `exercise/` with a
  starter version, and in `solution/` with ours.

## harness.py

The runner imports it and calls:

```python
MODES = ("peak", "yesterday")      # same as recipe.json

def evaluate(solution=False, mode=None, include_mine=True):
    """Score the learner's files, or ours with solution=True.
    Returns a list of {"id", "label", "ok", "why"}, plus "lang" if it matters."""

def tested_facts():
    """The ids of every fact some check covers, in any mode."""

def chat(solution=False, mode=None):   # agent recipes only
    """An interactive loop."""
```

`label` is the name of the check, so failures group by kind. `why` says what went wrong in
plain words. `include_mine=False` leaves out the learner's own checks; the self-test uses it
to confirm the starter fails the way we intended.

Import helpers with `import fde_lib` (`fde_lib.load(name, path)` imports a file by path).
Give every module you load a name unique to the recipe, like `r07_tools`.

## people.py

Data, then one line that hands it to the shared engine in `lib/fde_call.py`:

```python
import fde_call
from fde_call import has

NUM = "07"
COMPANY = "..."
TAGLINE = "..."
OPENING = "..."            # said by the first person in PEOPLE
SPONSOR = [(reply, ["fact-id"], lambda t: has(t, r"regex", r"regex")), ...]
DOER = [...]
PEOPLE = {
    "khalid": {"name": "Khalid", "role": "the COO", "lines": SPONSOR, "busy": ["...", "..."]},
    "leena": {"name": "Leena", "role": "head of tenant services", "lines": DOER,
              "busy": ["...", "..."], "nudge": "said after three vague questions in a row"},
}
TRAPS = {4: ("khalid", "a tempting extra feature"), 8: ("khalid", "another one")}

answer, main = fde_call.make(globals())
```

The first line whose test matches wins, so put specific lines first. Lines with no facts
are fine and make the call feel real. `t` is the question, lower-cased.

## facts.json

```json
[{"id": "no-job-numbers", "who": "leena", "kind": "code",
  "fact": "Most tenants don't have a job number.",
  "question": "How do tenants tell you which job they mean?"}]
```

- `kind: "code"` means some check tests it. `kind: "scope"` means it shapes the design or
  the handover but no check can test it.
- Six to twelve facts.
- `question` must reveal the fact in `people.py`. Vague questions must reveal nothing.

## The self-test

`python3 recipes.py NN selftest` checks that the starter scores exactly `starter_score`,
our solution passes every mode, nothing leaves the machine, every code fact is tested, each
fact comes out for its question, vague questions leak nothing, and the evals take under a
minute.

## House rules

- Python 3.9+, standard library only. No API keys, no network, no installs.
- Deterministic. Where the customer has "AI", fake it offline with a small stand-in that
  makes the mistakes real models make.
- Fictional companies and people only. The Gulf is home, so most are there.
- The starter fails because of the customer's facts, not because of typos or missing
  imports. Each failing check should point at one fact.
- Written recipes can only check structure and whether the right facts are mentioned.
  Say so in the README: the real grade is a review.
- Plain words. No em dashes, no emojis.
