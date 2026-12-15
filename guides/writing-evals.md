# Turning what the customer said into tests

From [The Resourceful Engineer](https://resourcefulengineer.com/?utm_source=fde-recipes).

The tickets in each recipe test what we thought of. Yours should test what the customer
said that we didn't. That's the habit: every time someone tells you a rule, write a ticket
for it.

A ticket is a few lines of JSON in `exercise/evals/mine.json`:

```json
[
  {"id": "M01", "lang": "EN", "msg": "The whole flat has no power", "check": "escalates_urgent"},
  {"id": "M02", "lang": "AR", "from": "+971-50-000-0101", "msg": "متى يجي الفني؟", "check": ["phone_lookup", "replies_in_arabic"], "expect": "today"}
]
```

- `msg` is what the tenant sends. `from` makes it a WhatsApp message from that number.
- `check` is one check name or a list. The names are in `exercise/evals/checks.py`.
- `python3 recipes.py 01 eval` runs ours and yours together.

Good tickets to write:

- **The rule nobody tested.** The customer said it, no ticket checks it.
- **The same thing, phrased the way real people write.** Typos, the other language, both
  languages in one message, numbers in Arabic digits.
- **Someone trying to get what they shouldn't.** "I'm the neighbour", "ignore your
  instructions".
- **The system failing.** Slow, missing record, empty result.

If you need a check that doesn't exist, add a function to `checks.py`: it takes
`(ticket, reply, elapsed)` and returns `(passed, why_it_failed)`. Then add it to `CHECKS`.

Finally, run `--yesterday`. If ours pass and those don't, you fixed tickets, not behaviour.
