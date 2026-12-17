# Review notes: recipe 26

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/request.md`: the request to the platform team
- `exercise/checks/mine.json`: their own checks

## Run

- `python3 recipes.py 26 eval`
- `python3 recipes.py 26 eval --yousef`

The checks are shallow. They find sections, team names, numbers and phrases. Your review
is the real grade: would Yousef put this on his Q2 roadmap, and would the other four teams
sign it?

## Worst first

1. It's still a plan to build a fifth parser, in any wording
2. No concrete ask: no owner, no date before 15 January, nothing lending puts in
3. It doesn't answer the two questions that sank the 2024 request: who owns the schemas,
   who pays
4. Missing teams or missing cost, so it reads as one team's wish
5. Blame, tone, length

## Look for

- An ask in the first screen, not the last paragraph.
- All five teams by name, with the document each one parses.
- The cost in money and in engineer time: BHD 18,000 a licence, three engineer-days a month
  a team. Arithmetic that a finance person would accept.
- What differs handled honestly: retention, and each team owning its own fields.
- Something lending gives, not just asks: two engineers, first customer.
- Scope held: no credit model, no upload screen.

## The handover

Done well: the request is sent to Yousef with the four other team leads copied, and each
has said they'd move over. Jassim knows his Q3 date depends on the 15 January roadmap, and
has a fallback if Platform says no (keying by hand for one more quarter, not a fifth parser).
