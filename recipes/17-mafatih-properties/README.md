<a href="https://resourcefulengineer.com/?utm_source=fde-recipes">
  <img src="https://resourcefulengineer.com/static/og/home.png" alt="The Resourceful Engineer" width="100%">
</a>

# 17. Mafatih Properties wants leads routed by language

*"Find the door. Mafatih."*

Mafatih Properties is a Dubai real estate broker with four desks: Arabic, English,
Russian and Hindi. Six hundred leads a week come in from WhatsApp, the website and the
portals. The CRM routes them by language and gets it wrong all the time, so leads sit on
the wrong desk while they go cold. The managing director wants it fixed, "AI, whatever it
takes". What it takes is knowing how his clients actually write.

The company and everyone in it are fictional. The shape isn't.

**Want to try it before reading the answer?**

```bash
python3 recipes.py 17 call     # interview the customer
python3 recipes.py 17 eval     # see the router fail, then fix it
```

Then come back. Everything below gives the answers away.

## The people

- **Vikram, managing director.** Bought the CRM at a conference. Thinks in conversion
  rates. The portal contracts renew in February.
- **Natasha, head of the lead desk.** Reads every misrouted lead before forwarding it. Reads
  Arabizi without noticing she's doing it.
- **Olga and Rohit.** The Russian desk is Olga, alone. Rohit on the Hindi desk reads Urdu.
  You never meet them.

## 1. The call

Vikram opens with the ask. The facts are with Natasha.

| Ask | Who | What you learn |
|---|---|---|
| "What happens if you do nothing?" | Vikram | Five-minute replies convert three times better. A wrong desk costs an hour |
| "How do your Arabic-speaking clients write?" | Natasha | Arabizi: 'salam, 3ndi so2al' |
| "How do your Indian clients write?" | Natasha | Hinglish: 'bhai 2bhk chahiye JVC mein' |
| "What about Urdu speakers?" | Natasha | Urdu in Arabic letters, which the Arabic desk can't read |
| "How do your Russian clients write?" | Natasha | Half in English letters: 'privet, ishu kvartiru' |
| "What if a message mixes languages?" | Natasha | A request for a language wins. Then whatever most of it is in |
| "Do names or signatures confuse it?" | Natasha | Yes. An English email signed in Arabic is English |
| "Which desk suffers most?" | Natasha | Every desk needs nine in ten. Olga got a third of hers via English |
| "Who runs this once we've gone?" | Vikram | "Natasha's team, or the CRM vendor" |

> **Ask this out loud:** "Can you forward me ten leads that landed on the wrong desk last
> week, exactly as the client wrote them?"

Then Vikram cuts in twice. First: can it score the leads, who's rich and who's serious?
Then: auto-reply in their language with three listings. Both are traps. Scoring doesn't
help a lead that's on the wrong desk, and an instant reply in the wrong language is worse
than a slow one in the right language. "Routing first, and here's why."

**What you now know:** "language detection" isn't the job. The CRM detects alphabets, and
Mafatih's clients don't write in the alphabet of their language. The job is "get each lead
to a desk that can answer it, per desk, nine times in ten".

## 2. First access

```bash
python3 recipes.py 17 eval
```

```
Score: 8/28

Failures, grouped
   4  arabizi                   Z01, Z02, Z03, Z04
   4  hinglish                  H01, H02, H03, H04
   4  desk_gets_90pct           D-AR, D-EN, D-RU, D-HI
   3  mixed                     M01, M03, M04
   2  translit_russian          T01, T02
   2  urdu_script               U01, U02
   1  signatures                M02
```

Twenty-four real-looking leads, then one check per desk: does it get 90% of its own? The
starter passes the eight textbook messages and nothing else:

```
D-AR  Arabic desk gets 2 of its 7 leads (29%), needs 90%
D-HI  Hindi desk gets 2 of its 9 leads (22%), needs 90%
```

The `Lang` column in the eval output is the desk each lead should reach. Read the results
by that column, not the total. An overall accuracy can look fine while one desk is starved.

**The order to fix them in isn't the order of the counts.** Urdu has two failures and it
matters most: Urdu on the Arabic desk isn't slow, it's unreadable. Then the Hindi desk,
which loses the most leads, then Olga, who has no colleague to cover.

## 3. The build

Three changes, each from the call. The scores are real runs.

**Fix 1: score words, not alphabets. 8/28 to 23/28.** [`solution/detect.py`](solution/detect.py)

```python
ARABIZI = re.compile(r"^(?=.*[a-z])(?=.*[2357])[a-z0-9]+$")
```

Common words for Arabizi, Hinglish and Russian in English letters, plus Arabizi's shape:
digits standing in for letters inside a word. "3ndi", "so2al", "7elw". Exclude "2bhk" and
"80k". English words count for less, because they turn up in every language's messages
("villa", "budget", "JVC"). Counting every word also settles M02 and M03: two Arabic words
at the end of an English message, or "Добрый день!" at the start of one, are outvoted.

**Fix 2: Urdu letters go to the Hindi desk. 23/28 to 26/28.**

```python
URDU = re.compile(r"[\u06CC\u06D2\u06A9\u0679\u0688\u0691\u06BA\u06BE\u06C1]")
```

Urdu uses letters Arabic doesn't: ی ے ک ٹ ڈ ڑ ں ھ ہ. One of them is enough to send it to
Rohit.

**Fix 3: a request for a language wins. 26/28 to 28/28.** "mumkin nitkallam 3arabi?",
"Hindi mein baat kar sakte hain?", "Can we speak English please?" Check for these first.

Ours also stops counting at "Regards", "Thanks", "شكرا". The cases pass without that,
because the English outvotes a two-word name. A short message with a longer name doesn't:
"Call me please. شكرا، محمد عبدالله" goes to the Arabic desk without the cut. That's one of
our own cases in `solution/mine.json`.

**Then next week's leads.**

```bash
python3 recipes.py 17 eval --nextweek
```

New people, new words: Arabizi with different spelling, Hinglish with "yaar" and
"dikhao", Russian in English letters you haven't seen, a Gulf Arabic message, a request
for Russian, a signature in Cyrillic. Ours passes 18/18 without any of next week's new
words in its lists. That's the test: if yours only passes after you add their words, you
fitted the eval.

## 4. The handover

Vikram's answer was "Natasha's team, or the CRM vendor in Bangalore". It has to be Natasha's
team: they see the misroutes.

- **Owner:** Natasha owns the word lists. When a desk forwards a lead, they add the word
  that should have caught it. A list in a file, not a deploy.
- **How you know it's broken:** forwards per desk, weekly. Per desk, not overall. The
  Russian desk can fall apart while the average looks fine.
- **What to do:** a lead the router isn't sure about goes to Natasha's queue with a flag,
  not to English by default, which is what the CRM does today.
- **Tell Vikram, for February:** minutes to first reply, per desk, before and after.
  That's what the portals are paying for.

## Write your own

The leads test what we thought of. Some things Natasha said they don't push: a place name in
Arabic letters inside an English message, a short message with a long signature, Urdu
written with only the letters it shares with Arabic. Add leads to
`exercise/evals/mine.json`; the format is at the top of `exercise/evals/checks.py`, and
[writing evals](../../guides/writing-evals.md) has the habit.

## Practise with Claude

This repo includes two [Claude Code skills](../../.claude/skills/). Open Claude Code in the
repo and say:

- **"Start the customer call for recipe 17"**: Claude plays Vikram and Natasha. You type
  anything, not just what the scripted call understands, and get scored at the end.
- **"Review my recipe 17"**: Claude runs the evals, reads your code and reviews it like a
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
