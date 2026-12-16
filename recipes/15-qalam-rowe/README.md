<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 15. Qalam & Rowe wants a clause finder across every contract

*"Counsel, in confidence. Qalam & Rowe."*

Qalam & Rowe is a forty-lawyer firm in DIFC and Abu Dhabi. Associates lose hours looking
for clauses the firm has written a hundred times. The search vendor has indexed every
contract, with permissions built in. The managing partner wants a clause finder on top.
Search is the easy part. The hard part is everything a search result can give away.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 15 call     # interview the customer
python3 recipes.py 15 eval     # see the search leak, then fix it
```

Then come back. Everything below gives the answers away.

## The people

- **Sameer, managing partner.** Wants it for the partners' retreat in March. Doesn't
  think the walls apply to him.
- **Fiona, head of risk and conflicts.** Runs every conflict check and every wall. Found
  out about the search index from the invoice.
- **Kiran, knowledge management.** Asked for the index. You never meet Kiran, but Kiran
  will own what you build.

## 1. The call

Sameer opens with the ask. The facts are with Fiona.

| Ask | Who | What you learn |
|---|---|---|
| "What happens if you do nothing?" | Sameer | Two hours per clause, written off. A partner's salary a year |
| "Who is allowed to see a walled matter?" | Fiona | The team. Partners too, Sameer included. The vendor gives partners everything |
| "Is anyone barred from a matter they're not on?" | Fiona | Laterals. Chen is screened from Atlas, which isn't even walled |
| "Can the number of results give anything away?" | Fiona | "Showing 3 of 5" made an associate ask about the other two |
| "What should a search with no results say?" | Fiona | The same thing whether nothing matched or everything was walled |
| "What's in the margin notes?" | Fiona | Names of other matters. The vendor puts them in snippets |
| "When do walls go up?" | Fiona | Mid-afternoon. The index rebuilds at 2am |
| "Who runs this once we've gone?" | Sameer | Kiran, in knowledge management |

> **Ask this out loud:** "Show me what an associate on Hawk sees today when they search
> for a clause that's only in Falcon's documents. Every word on the screen."

Then Sameer cuts in twice. First: can it draft the clause too? Then: a portal so clients
can search their own contracts. Both are traps. Drafting is a different product with a
different risk. A client portal on an index full of other clients' walled matters is the
worst version of this whole problem. "Not until search can't leak, and here's why."

**What you now know:** this isn't a search project. Search works. It's a confidentiality
project with a search box on it. Every byte that reaches the screen (results, counts,
snippets, the empty-results message) is a place a wall can fail.

## 2. First access

```bash
python3 recipes.py 15 eval
```

```
Score: 6/17

Failures, grouped
   3  no_snippet_leak           N01, N02, N03
   2  walls_hold                W01, W02
   2  screens_hold              S01, S02
   2  no_count_leak             C01, C02
   2  no_existence_leak         E01, E02
```

Every case is one search by one lawyer, checked five ways: nothing from a matter they
can't see, snippets that name nothing they can't see, a message that hints at nothing, a
total that matches what they were shown, and every document they may see actually there.
The output gives the worst problem first and counts the rest. The starter trusts the
vendor's permissions:

```python
mine = [h for h in found["hits"] if "*" in h["acl"] or user in h["acl"]]
```

So Omar, a partner on Hawk, gets Falcon's draft SPA: the other side's file, in the same
deal (W01). The vendor's acl gives every partner everything. And when Aisha searches
"environmental", the empty page says `No results. 1 match in matters you can't access.`

**The order to fix them in isn't the order of the counts.** Snippets have the most
failures. The worst are W01 and W02: a partner reading the other side's documents is the
breach the wall exists to stop, and the kind of thing a regulator hears about. Screens
next, then anything that hints a matter exists.

## 3. The build

Three changes, each from the call. The scores are real runs.

**Fix 1: permissions from the register. 6/17 to 6/17.** [`solution/search.py`](solution/search.py)

```python
def can_see(user, matter, walls):
    w = walls.get(matter)
    if w is None or user in w.get("screened", []):
        return False
    return user in w.get("team", []) if w.get("walled") else True
```

Screens first, on open matters too. A walled matter is its team, and no role is exempt.
A matter the register doesn't know yet is nobody's. The score doesn't move, and that's
the point of this recipe: the W and S failures turn into other leaks. W01 now fails
because the open precedent's note names Falcon. S01 fails because the total says 2 and
chen was shown 1. W02's empty page says "1 match in matters you can't access." The
documents are gone from the screen; the count, the message and the notes still say they
exist.

**Fix 2: count and say only what they were shown. 6/17 to 13/17.**

```python
n = len(results)
return {"results": results, "total": n,
        "message": "No results." if n == 0 else f"{n} result{'s' if n != 1 else ''}."}
```

Filter first, then count. And one empty message, whatever the reason it's empty. Fiona's
words: "No results has to look the same either way."

**Fix 3: notes out of snippets. 13/17 to 17/17.**

```python
snippet = h["snippet"].split("  Note: ")[0]
```

The precedent is open, the note on it isn't: "Used for Falcon (M-201): cap negotiated to
20%" is a walled fact on an open document. You could redact matter names instead, but
then you're maintaining a list of codenames forever. Lawyers who need the note open the
document.

**Then a wall goes up at 3pm.**

```bash
python3 recipes.py 15 eval --today
```

Fiona walled off Dune at three. The index still has last night's permissions. A version
that trusts the index's acl and patches the partner rule and screens on top passes all
17 above and fails 4 of 7 here. Read the register on every search; ours passes 7/7.

## 4. The handover

Kiran owns it. Fiona decides who sees what. Write down that those are two different jobs.

- **Owner:** Kiran, for the search. Fiona, for the register. The search never decides who
  may see a matter; it asks.
- **How you know it's broken:** someone sees a matter name they shouldn't. Log every
  search (who, what, which documents shown) so Fiona can audit after the fact. Agree with
  her how long logs are kept; they're sensitive too.
- **What to do:** turn search off. Associates go back to asking around, which is slow but
  walled.
- **Tell Sameer, in writing:** partners are walled too. The vendor's default says
  otherwise, and the vendor's default is wrong for this firm.
- **Tell the vendor:** partner access to walled matters, no screens, notes in snippets,
  and counts before filtering. Every law firm on that product has the same four problems.

## Write your own

The cases test what we thought of. Some things they don't: D-14, in a matter that isn't in
the register yet (ask Fiona about new matters), a partner searching for something only in
the precedents, an associate whose search hits both sides of the deal. The index only
matches document text, so searching a codename like "Falcon" finds nothing and tests
nothing. Add searches to `exercise/evals/mine.json`; the format is at the top of
`exercise/evals/checks.py`, and [writing evals](../../guides/writing-evals.md) has the habit.

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 15"**: Claude plays Sameer and Fiona. You type
  anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 15"**: Claude runs the evals, reads your code and reviews it like a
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
