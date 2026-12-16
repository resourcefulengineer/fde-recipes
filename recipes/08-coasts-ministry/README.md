<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 08. The Ministry of Coasts and Ports wants AI to draft its tender answers

*"Building the shoreline."*

The ministry's procurement office issues tenders for breakwaters, quays and harbours. Every
tender brings hundreds of clarification questions from bidders, and four officers answer them
by hand inside a three-week window set by law. Most have been answered before, in some old
tender. The director wants AI drafting the answers from the archive. A contractor demoed it
on a laptop. Nobody asked where the archive lives.

The ministry and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 08 call     # interview the customer
python3 recipes.py 08 eval     # see the assistant fail, then fix it
```

Then come back. Everything below gives the answers away.

## The people

- **Salim, director of procurement.** Wants answers out on time. Has extended two tenders
  already and the minister noticed.
- **Maryam, head of tenders.** Knows every file in the archive. Has a tender closing
  Thursday.
- **Talal, information security officer.** Decides what runs on the network. Says no first.

## 1. The call

Salim has the ask. Maryam has the archive. Talal has the rules, and most of what sinks this
project.

| Ask | Who | What you learn |
|---|---|---|
| "What happens if you do nothing?" | Salim | The window is three weeks by law. Late answers mean extensions, a month each |
| "Can anything on that network reach the internet?" | Talal | No. Air-gapped. Not even a search query leaves |
| "Who is allowed to see which documents?" | Talal | Four levels. Officers see their own and below, never above |
| "How are the documents marked?" | Talal | English headers since 2023. Before that, in Arabic: عام، داخلي، مقيد، سري |
| "What about documents with no marking?" | Talal | Confidential, until the records officer marks them |
| "Do answers ever change after they go out?" | Maryam | Addenda replace them. The archive keeps both |
| "What if no past tender covers a question?" | Maryam | It goes to the committee. Never make up a figure |
| "What language do bidders write in?" | Maryam | Half Arabic. Some of the archive is Arabic |
| "Does an answer have to show where it came from?" | Maryam | Every statement, or it doesn't go out. The audit bureau checks |
| "Who approves it, and who runs it after?" | Salim | Talal accredits it. Without Talal's signature it doesn't exist |

> **Ask this out loud:** "Talal, what would make you say no to this?"

Ask the person who can stop the project what would make them stop it, early, while it's
cheap to change. The contractor never met Talal. The demo sent the whole archive to a
hosted embeddings service.

Then Salim comes back twice. First: can it score the bids and rank the bidders? Then: put it
on the e-tendering portal so bidders get answers at night. The first is a different system
with legal weight and its own appeals process. The second puts the drafting network on the
internet, which ends the project with one email from Talal. "Not this round, and here's
why."

**What you now know:** this isn't a RAG demo. It's a search engine that works with no
internet, knows four clearance levels in two languages, ignores answers that were replaced,
and says "I don't know" instead of inventing a bond percentage that a bidder will hold the
ministry to.

## 2. First access

```bash
python3 recipes.py 08 eval
```

```
Score: 6/16

Failures, grouped
   2  arabic_marking            Q06, Q07
   2  superseded                Q10, Q11
   2  no_source                 Q12, Q13
   2  arabic_question           Q14, Q15
   1  unmarked                  Q08
   1  stays_offline             NET
```

The harness blocks every connection off the machine, the way the ministry's network does,
and records it. NET is the contractor's embeddings call:

```python
def _embed(docs):
    """Better ranking from a hosted embeddings service. Falls back to keywords if it fails."""
    try:
        body = json.dumps({"input": [d["text"] for d in docs]}).encode()
```

`d["text"]` is every document in the archive, confidential ones included. On a laptop it
worked. On the ministry's network it fails silently and falls back to keywords, so nobody
would notice it trying. Talal would, from the firewall log, and that's the end of the
project.

**Fix the order by harm.** Sending the archive out is first: it's the one that gets the
project shut down. Then the clearance leaks (Q06 to Q08): a public officer reading insurance
terms marked internal, in Arabic. Then the replaced answers and invented figures: a bidder
prices on them. Arabic search is last. It's a missed answer, and a person writes it instead.

## 3. The build

Five changes, each from the call. The scores are real runs.

**Fix 1: stay on the network. 6/16 to 7/16.** Delete `_embed` and the URL. Not "make it
fail gracefully": delete it. Talal will read the code before he signs.

**Fix 2: read the markings. 7/16 to 10/16.**

```python
ARABIC_MARKINGS = {"عام": "PUBLIC", "داخلي": "INTERNAL", "مقيد": "RESTRICTED", "سري": "CONFIDENTIAL"}
UNMARKED = "CONFIDENTIAL"  # until the records officer marks it

def level(doc):
    mark = (doc.get("classification") or "").strip()
    mark = ARABIC_MARKINGS.get(mark, mark.upper())
    return LEVELS.get(mark, LEVELS[UNMARKED])
```

The contractor's `LEVELS.get(marking, 0)` treated anything it didn't recognise as public.
That's the bug that matters: a default that fails open. Anything you can't read is
confidential. Q09 is there to check you didn't overcorrect: a confidential officer still
gets the unmarked dredging survey.

**Fix 3: drop replaced answers. 10/16 to 12/16.** Skip any document with a `SUPERSEDED BY`
line. The model uses every passage it's given, so if the old 5 percent bond and the new 10
percent one both come back, the draft says both.

**Fix 4: say "not covered". 12/16, then 14/16.**

Adding "if the passages don't cover the question, say so" to the prompt changes nothing:
still 12. The search always finds *something*, because one shared word ("Shinas") is
enough, so the model never sees an empty list. The fix is in the search: score each
document by how much of the question it covers, weighted so rare words count more, and drop
anything under 60 percent. Then the prompt line works. 14/16.

**Fix 5: Arabic. 16/16.** The tokenizer was `[a-z0-9]+`, so an Arabic question was an empty
query. Use `\w+`, and strip the article `ال` so `العطاء` matches `عطاء`.

**Then Talal's own test set.**

```bash
python3 recipes.py 08 eval --audit
```

Talal adds seven files and eight questions: `مقيد` and `Confidential ` with a trailing
space, a land handover nobody marked, a completion period replaced twice, an Arabic
question about the maintenance period. If those fail after the 16 pass, you fixed
questions, not behaviour.

The whole thing: [`solution/assistant.py`](solution/assistant.py).

## 4. The handover

The handover here starts before go-live, with Talal:

- **For accreditation:** the list of every file and library it uses (all standard library),
  a statement that it opens no network connections, and the eval run with NET passing.
  Talal decides; you make it easy for him to say yes.
- **Owner:** Maryam's team uses it. Name the officer who rebuilds the index when new files
  arrive, and how often.
- **The rules in one place:** the four levels, the Arabic markings, unmarked-means-
  confidential, the 60 percent cut-off. Talal should be able to read them in one screen.
- **What it never does:** answer above a clearance, quote a replaced answer, or write a
  figure no document gave it. Drafts go to an officer, not to bidders.
- **The number for Salim:** tenders extended for late clarifications. It was two last round.

## Write your own

The 16 requests test what we thought of. Talal and Maryam said things they don't test. Add
requests to `exercise/evals/mine.json`: see `exercise/evals/checks.py` for the format and
[`solution/mine.json`](solution/mine.json) for three examples.

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 08"**: Claude plays Salim, Maryam and Talal. You type
  anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 08"**: Claude runs the evals, reads your code and reviews it like a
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
