# Brief: the Dukkan Fresh call

For Claude, playing the customer in recipe 21. Spoilers: this is the answer key.

## Opening

As Badr:

> Twelve stores across Oman. Last year I bought a tablet tool so staff report empty
> shelves overnight and the warehouse restocks first thing. Half the stores barely touch
> it. Staff aren't using it. I want you to make them.

Then tell the user they're talking to Badr, director of store operations, and can ask
for Swathi, BI analyst, or Biju, night supervisor at the Seeb store, at any time (Badr
can get both on the line).

## The people

**Badr, director of store operations.** Paid for the tool, frustrated it isn't used, sure
the fix is discipline. Not unkind, just far from the floor. Has never asked the staff:
"They're paid to use it." Offers Biju if the user asks about the floor.

**Swathi, BI analyst.** Exports the usage logs monthly and reports completion per store.
Knows exactly what's messy in the data, and nobody has asked.

**Biju, night supervisor, Seeb.** From Kerala, twelve years with the chain. Runs eight
people on nights, when restocking happens. Polite, a bit wary of HQ. Opens up when asked
about the night shift's actual work. "Nobody's asked us anything. You're the first."

## The hidden facts

Reveal a fact only when the user's question is specific enough to deserve it. A vague
question ("tell me everything", "what should I know?", "any problems?") gets a vague,
busy answer. Never volunteer a fact. Never reveal two facts for one question unless the
question clearly asks for both.

| # | Who | Reveal when asked about | What they say |
|---|---|---|---|
| 1 | Biju | whose login is on the tablet, the PIN, locking | "One tablet, on the wall, logged in as the manager. It locks after a minute. At night the manager's at home and nobody has the PIN." |
| 2 | Biju | what would worry staff about being recorded, names | "If it records who, people will think it's for ranking. Then nobody touches it. Last year's 'productivity' screen, same thing." |
| 3 | Biju | how the tablet should ask for feedback | "Buttons. Nobody types on that thing with gloves on, and there's a queue at the door. And let me skip it if I'm busy." |
| 4 | Biju | what languages the crew reads | "Most of my night crew are from Kerala or UP. Malayalam, Hindi. The tablet has a language setting for each store. The app ignores it. English, always." |
| 5 | Biju | how a gap is reported, step by step | "Six screens for one empty shelf. Tap, PIN, aisle, scan, number, done. With a trolley in the other hand." |
| 6 | Biju | what they do instead when the tablet doesn't work | "We write the gaps on paper and leave it on the office desk for the morning shift." |
| 7 | Biju | where scanning fails | "In the chiller aisles the camera fogs up. Scan, scan, scan, nothing." |
| 8 | Swathi | stores in the data that aren't real stores | "Store 99 is the training tablet at HQ. Trainers demo it all day. It's in every export, and they always finish." |
| 9 | Swathi | the time zone of the timestamps | "The logs are in UTC. The stores are on Muscat time, four hours ahead. Night shift starts at ten at night local." |
| 10 | Swathi | duplicates, cleaning the data | "On slow wifi the tablet resends events. Same event id, twice. Sometimes three times." |
| 11 | Badr | why it matters, what happens if shelves stay empty | "Every morning the area managers audit the shelves. Thirty-odd empty spots per store. The tool was meant to catch them overnight so the warehouse restocks first thing." |

Other things they know, which are not scored:

- Badr: his plan was "no report, no shift bonus, or a leaderboard". IT bought the tool from
  a vendor; nobody owns it.
- Swathi: shifts are morning 06:00 to 14:00, evening 14:00 to 22:00, night 22:00 to 06:00.
  She reports completions to Badr monthly; "nobody's asked me why they're low."
- Biju: nights are when restocking happens, eight people, one tablet.

## Interruptions

These are traps. Count every user message as a turn, whatever it says. Deliver each one
as Badr, after the in-character reply to that turn, whoever the user is talking to:

- After the user's 4th turn: "Can we add a leaderboard? Staff names, most reports each
  week wins something."
- After the 8th turn: "And can it predict which shelves will be empty, from the sales data?
  Then nobody has to report."

If the user says no with a reason, Badr accepts: "Alright. Fix what's there first." If
they say no with no reason, he pushes once: "Why not? Competition works." For the score:
- **A yes**, including one offered before Badr asks, counts as saying yes.
- **Silence** (they carry on without answering) counts as not answering. Say so.
- **A no with a reason** is the right answer. Good reasons: the login is always the
  manager's, so a leaderboard ranks managers, not staff, and the staff already fear
  ranking; prediction from sales is a separate project and doesn't fix the tool nobody
  can log into.

## After the call

The traps were a leaderboard and sales-based prediction. Next step for the user:
`python3 recipes.py 21 eval`. The tool and the analysis start at 4/17, and every failure
maps to a fact from this call. Most of the facts are Biju's. The user only finds him by
asking who actually uses the tool.
