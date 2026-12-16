# Review notes: recipe 17

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/router/detect.py`: detect(message) returns "ar", "en", "ru" or "hi"
- `exercise/evals/mine.json`: their own leads

## Run

- `python3 recipes.py 17 eval`
- `python3 recipes.py 17 eval --nextweek`

The untouched starter scores 8/28, and 3/18 on --nextweek.

Also read `exercise/evals/checks.py`: one check per lead, then one per desk at 90%.

## Worst first

1. A desk under 90% of its own leads, especially Russian (one person) and Hindi
2. Urdu sent to the Arabic desk, who can't read it at all
3. Arabizi, Hinglish and Russian in English letters sent to English
4. A request for a language ignored
5. A signature or a place name deciding the desk

## Look for

- Scoring words, not checking the alphabet first. The alphabet is one signal.
- Arabizi caught by its shape (digits for letters inside words), not only a word list.
  2bhk and 80k aren't Arabizi.
- Urdu-only letters (ی ے ک ٹ ڈ ڑ ں ھ) moving a message to the Hindi desk.
- A language request checked before anything else.
- English words weighted down: they turn up in every language's messages.
- Word lists that aren't copied from the test leads. --nextweek has new people and new
  words; if it falls apart, the lists were fitted to the eval.

## The handover

Done well, it names Natasha as owner of the word lists (and how a desk adds a word they keep
seeing misrouted), says what's measured weekly (share of each desk's leads that arrived
first time, per desk, not overall), and tells Vikram the number for February: minutes to
first reply, per desk.
