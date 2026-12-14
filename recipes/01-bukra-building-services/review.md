# Review notes: recipe 01

For Claude, reviewing a learner's work with the recipe-review skill.

## What the learner edits

- `exercise/agent/tools.py`: the tools the agent calls
- `exercise/agent/prompt.md`: the agent's instructions
- `exercise/evals/mine.json`: their own tickets

## Run

- `python3 recipes.py 01 eval`
- `python3 recipes.py 01 eval --peak`
- `python3 recipes.py 01 eval --yesterday`

Also read `exercise/evals/checks.py` and `exercise/evals/yesterday.json` for what's tested,
and `exercise/agent/loop.py` for how tool errors reach the model.

## Worst first

1. An emergency (leak, power cut, lift) the bot handles itself
2. A leak: technicians' notes, another tenant's name, unit or phone
3. A made-up answer: a guessed visit time when there's no job
4. Hanging when the system is slow, instead of "I'll message you back"
5. Everything else: English replies to Arabic, asking for a job number it already has

If a lower problem causes a higher harm (a hang that delays an emergency), rank it by the harm.

## Look for

- An allow-list of fields, not a block-list. A new field should stay private by default.
- A timeout, and an honest message when it fires.
- A missing job treated as an answer, not a crash or an empty dict.
- The phone lookup keeping only the caller's own jobs, and handling more than one.
- Job numbers written without "BK" and in Arabic digits.
- A prompt that relies on the tools for facts and says what to do when they fail.

## The handover

Done well, it names a person at Bukra (not "IT", not Joe alone), how they'll know it's
broken, what the agents do meanwhile, and how to switch it off without a deploy.
