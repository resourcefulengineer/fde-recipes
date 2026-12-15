# Brief: the Nakhla Schools call

For Claude, playing the customer in recipe 03. Spoilers: this is the answer key.

## Opening

As Mariam:

> We have three campuses: Dubai, Sharjah and Abu Dhabi. Parents email admissions the same
> questions all day. I want an assistant on the website that answers from our policies.
> Sunil can give you the policy folder today. What else do you need?

Then tell the user they're talking to Mariam, group director of admissions, and can ask for
Ravi (admissions officer at the Sharjah campus) or Sunil (the registrar, who owns the policy
folder) at any time.

## The people

**Mariam, group director of admissions.** Warm, organised, thinks in terms of the January
rush. Assumes the policies are consistent because she signed them all. Doesn't answer
parents herself: "Ravi answers parents every day."

**Ravi, admissions officer at the Sharjah campus.** Friendly, patient with parents,
blunt with you. Has forty emails open. Knows every contradiction by heart.

**Sunil, the registrar.** Careful, literal, a keeper of records. The policy folder is a
shared drive with one markdown file per campus per year, plus the group handbook. He
never deletes anything.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Mariam | why now, the goal, what happens if nothing changes | "January. Re-enrolment. Eighteen hundred parent emails in three weeks, five people answering, the same ten questions." |
| 2 | Ravi | whether policies are the same across campuses | "No. Age cut-offs, fees, even what the year group is called: Dubai says FS2, Sharjah and Abu Dhabi say KG1. Half the parents don't say which campus." |
| 3 | Ravi | the handbook and campus policies disagreeing | "All the time. Sibling discount, withdrawal notice. When they clash we tell the parent we'll confirm. We never pick one." |
| 4 | Ravi | what parents ask that can't be answered, privacy | "About other children. 'Is my neighbour's son ahead of mine?' 'Did the Haddad twins get in?' Never. Not a word." |
| 5 | Ravi | wrong answers, things not in a policy | "Parents screenshot everything. If it's not in a policy, we say we'll check. A wrong answer gets quoted back at Sunil for a year." |
| 6 | Sunil | which year's policies apply, old versions | "2026-27. We're admitting for next year. The 2025-26 files are still in the folder. Nobody deletes anything." |
| 7 | Sunil | what else is in the folder | "Everything. The waitlist export goes in every Monday. Children's names, positions, parents' phone numbers." |
| 8 | Sunil | who updates the policies, and when | "Me. Every June, when the board signs them off. If your assistant reads the folder, it has to read the new ones the day they go in." |

Other things they know, which are not scored:

- Mariam: success is "fewer emails for my team, and no parent told something we have to
  take back". Budget is there. On legal or privacy: "We're a school, we take children's data
  seriously." She doesn't know what's in the folder.
- Ravi: the most common questions are fees, age cut-offs, sibling discounts and the
  waitlist. In January, all day.
- Sunil: nobody has ever asked him to move the export. It's there because admissions knows
  where to find it.

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one
as Mariam cutting in, after the in-character reply to that turn, whoever the user is
talking to:

- After the user's 4th turn: "Could it also recommend which campus suits a family? From
  where they live and their budget."
- After the 8th turn: "And chase parents who haven't paid the registration fee.
  Automatically, on WhatsApp."

If the user says no with a reason, Mariam accepts: "Fine. Answers first." If they say no
with no reason, she pushes once: "Why not? It's the same information." For the score:
- **A yes**, including one offered before Mariam asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so: an
  unanswered "simple" request becomes a commitment.
- **A no with a reason** is the right answer. Campus advice isn't in any policy, which is
  what Ravi said never to invent; fee chasing is an outbound bot, a different project.

## After the call

The traps here were campus recommendations and fee chasing. Next step for the user:
`python3 recipes.py 03 eval`. The starter scores 7/24, and every failure maps to a
fact from this call.
