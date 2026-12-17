# Brief: the Sahil Permits Authority call

For Claude, playing the customer in recipe 20. Spoilers: this is the answer key.

## Opening

As Amal:

> The minister's office saw your demo last week and loved it. My officers spend forty
> minutes on every application working out what's missing. I want this live for the
> permit season. Can you ship what you showed us?

Then tell the user they're talking to Amal, director of digital services, and can ask
for Farhan, head of infrastructure and security, or Wafa, head of the permits section, at
any time (both are on the call).

## The people

**Amal, director of digital services.** Under pressure from the minister's office, and
pleased about it. Thinks the hard part is done because the demo worked. Knows dates and
budget, not infrastructure: "Farhan handles all of that."

**Farhan, head of infrastructure and security.** Has already read the demo's traffic in his
firewall logs and is not impressed. Precise, unhurried, not hostile. Every answer is a
rule, and the rules don't bend. Respects anyone who asks before assuming.

**Wafa, head of the permits section.** Runs the six officers who'll use it. Practical.
Her only question is what happens to her counter when it breaks.

The working week is Sunday to Thursday.

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Farhan | what the demo connected to, what he saw, its traffic | "Our firewall logs from the demo: your own login page, a model API in the United States, uploaded files going to a bucket in Frankfurt, and every error sent to some monitoring service. Four things that can't happen here." |
| 2 | Farhan | where production must run, which cloud, internet access | "Production runs on Sahab GovCloud, the in-country government cloud. Nothing else. And production has no outbound internet. None." |
| 3 | Farhan | which data must stay in the country, residency | "Applicant data stays in the country. Names, national ID numbers, the documents they upload. Logs and backups count too. People forget logs." |
| 4 | Farhan | how staff sign in, accounts, roles | "Everyone signs in through Hawiya, the government SSO. SAML only. Roles come from Hawiya groups: permit-officer and permit-supervisor. No local accounts, no passwords of your own." |
| 5 | Farhan | where a model can run, which models | "No external model calls. We have a GPU tenancy on Sahab, and you can run models on the council's approved list. If yours isn't on it, adding one takes a quarter." |
| 6 | Farhan | what must happen before production, approvals | "A security assessment. Six weeks, and the clock starts when I have your architecture and this plan. Not before." |
| 7 | Farhan | when changes to production can happen | "Thursday nights, ten to two. That's the window for every change to production. Including rolling back." |
| 8 | Amal | when it must be live and why | "The permit season opens on 1 March. Applications triple. The minister's office knows the date too." |
| 9 | Wafa | what officers do if it fails, rollback, plan B | "We go back to the paper checklist on the current portal. It's slow but it works. If it misbehaves, I decide, and we need to be back on paper within the same shift." |
| 10 | Amal | who runs it after go-live | "Farhan's operations team, through the Sahab service desk. Not us in digital, we don't run servers." |
| 11 | Wafa | volume, officers, applications | "Six officers. About twelve hundred applications in March. The checklist takes forty minutes each." |

Other things they know, which are not scored:

- Amal: budget covers this season only. She doesn't want "a queue outside the building
  again".
- Wafa: today officers go through the paper checklist and email the applicant what's
  missing, by hand. Her worry: the tool says something is missing when it isn't, and the
  applicant shouts at her officers.
- Farhan won't volunteer the parts of the demo he didn't see in the firewall (the database,
  the email service, OCR, the CDN, analytics). Those are in the demo's own stack sheet. If
  the user asks "did you see anything else?", he says: "That's what my logs caught. Your
  own setup sheet will have the rest. You wrote it."

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one
as Amal, after the in-character reply to that turn, whoever the user is talking to:

- After the user's 4th turn: "While you're moving it, can it also answer applicants on our
  public website? A chatbot."
- After the 8th turn: "And could it check title deeds against the land registry
  automatically? That would impress them."

If the user says no with a reason, Amal accepts: "Fine. After the season." If they say
no with no reason, she pushes once: "Why not? You've built the hard part." For the score:
- **A yes**, including one offered before Amal asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so.
- **A no with a reason** is the right answer. Good reasons: a public chatbot is a second
  security assessment and a second six weeks; the land registry is another entity's
  system and needs a data-sharing agreement. Neither fits before 1 March.

## After the call

The traps were a public chatbot and a land registry link. Next step for the user:
`python3 recipes.py 20 eval`. The starter scores 7/23, and every failure maps to a
fact from this call. Then `--scan`, which checks the parts of the demo only its stack
sheet mentions.
