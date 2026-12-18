<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 30. Yours: write up a real engagement as a recipe

The other 29 are ours. This one is the engagement you had last quarter, with the names
changed.

Writing one up is the best practice there is. You have to say what the customer told you,
which of it you found too late, and what the first version got wrong. That's the review
most of us never do.

## How

1. **Change every name.** Company, people, systems, cities if they'd identify anyone. Keep
   the shape: what they asked for, what sank it, what you built.
2. **Write the facts first.** Six to twelve things the customer knew that changed the
   design. For each: who knew it, and the question that would have found it on day one.
   Most engagements have two or three you found in week three. Those are the good ones.
3. **Decide what the learner fixes.** An agent, a script, a query, a document. Give them a
   starter that fails because of the facts, not because of a typo.
4. **Write the checks.** One check per thing that would hurt the customer. Every code fact
   needs at least one.
5. **Follow the format.** [How a recipe is built](../../guides/recipe-format.md) has the
   folder, the files and the self-test. Copy [recipe 01](../01-bukra-building-services/)
   and change it.
6. **Run `python3 recipes.py NN selftest`** until it passes.

Then open a pull request. We read every one.

## A checklist before you send it

- [ ] Nobody could recognise the customer, and nothing in it is confidential
- [ ] The call hides the facts behind specific questions; vague ones get nothing
- [ ] The starter fails, and every failure maps to a fact
- [ ] Our solution passes every mode
- [ ] The README tells the story with real numbers from real runs
- [ ] The handover names a person, not a team

## Not ready to write one?

Bring it to a session instead. We take real engagements apart in
[the course](https://maven.com/mfaz/fde-customer-half?utm_source=fde-recipes), with a
live debrief.

---

[resourcefulengineer.com](https://resourcefulengineer.com/?utm_source=fde-recipes) ·
[guides](https://resourcefulengineer.com/guides/?utm_source=fde-recipes) ·
[field notes](https://resourcefulengineer.com/blog/?utm_source=fde-recipes)
