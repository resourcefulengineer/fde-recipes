"""
The call. Shaikha (chief digital officer, new), Varun (data engineer) and Hannah (managing
editor) answer only what you ask. Majed, who started the project, has left.

    python3 recipes.py 22 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 22".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "22"
COMPANY = "Majlis Media"
TAGLINE = "The Gulf, told straight."
OPENING = ("I've been here six weeks and I inherited your project. I'm told it's half done. I want "
           "it finished by the end date, and I want it to be worth finishing. Where are we?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
SHAIKHA = [
    ("Varun. He owns the number, he'll report it after you've gone.",
     ["owner"],
     lambda t: has(t, r"\bown|after (you|we|go.?live)|maintain|runs? (it|this)|report (it|the number)|"
                   r"once (we|you).{0,4}(gone|left|leave)")),
    ("Readers who've read three or more free articles this month. Before that they're not ready "
     "to pay, and pushing premium at them just annoys them.",
     ["three-free"],
     lambda t: has(t, r"premium|which readers|who should see|paywall|subscriber only")),
    ("The end date stays. 26 February. Same budget. I'm not asking for more, I'm asking for "
     "different.",
     ["end-date"],
     lambda t: has(t, r"end date|deadline|budget|more time|extend|when (does|do) (it|we|this) (end|finish)|timeline")),
    ("I don't care about page views. Advertisers pay less every quarter. I need subscriptions: "
     "trial sign-ups from article pages. That's the number.",
     ["new-metric"],
     lambda t: has(t, r"number|metric|success|measure|kpi|care about|what (do|would) you (want|need)|"
                   r"goal|worth finishing|what matters")),
    ("Ask Varun, he has the data.",
     [],
     lambda t: has(t, r"today|current|rate|data|dashboard|tracking|how many")),
    ("Hannah will tell you what the newsroom will and won't accept. Listen to her.",
     [],
     lambda t: has(t, r"editor|newsroom|journalis|editorial|headline")),
    ("Majed? He left in October. Good at his job. Different priorities.",
     [],
     lambda t: has(t, r"majed|before you|previous|old (sponsor|boss)")),
]

VARUN = [
    ("Majed signed the charter. He left in October and Shaikha started in November. Nobody's "
     "re-signed anything. We've just kept building.",
     ["sponsor-left"],
     lambda t: has(t, r"sign(ed)? (off|the)|who (approved|sponsored|started|owns? the project)|sponsor|"
                   r"still here|charter.{0,20}who|majed")),
    ("Pages per visit, from 1.6 to 2.2. That's what the charter says.",
     ["old-metric"],
     lambda t: has(t, r"original|charter|old (metric|number|target)|was the (metric|number|target)|"
                   r"pages? per visit|page views?")),
    ("We can't. The subscribe button on articles isn't tagged. We see sign-ups, not where they "
     "came from. That's about two weeks of tracking work before any number means anything.",
     ["no-attribution"],
     lambda t: has(t, r"which article|came from|attribut|track(ed|ing)?|tagg?(ed|ing)?|where .{0,20}sign.?ups? (come|came)")),
    ("0.9 trial sign-ups per 1,000 article views. That's the last eight weeks, from the "
     "subscriptions dashboard.",
     ["today-value"],
     lambda t: has(t, r"sign.?up rate|rate today|today|right now|currently|baseline|how many (sign|trial)")),
    ("Half of what's left is the video carousel under every article. Then a 'more from this "
     "author' rail, and an A/B test setup for headlines. The carousel was all about page views.",
     ["carousel"],
     lambda t: has(t, r"what.s left|left (in|to do)|remaining|rest of the (plan|work)|next steps|backlog|still to (do|build)")),
    ("The recommender's live on 20 percent of article pages. It works. It's pointed at the old "
     "number.",
     [],
     lambda t: has(t, r"where are we|status|progress|built so far|done so far|live")),
    ("Shaikha decides now. Ask her.",
     [],
     lambda t: has(t, r"premium|end date|budget|decide")),
]

HANNAH = [
    ("No sign-up prompts on breaking news or public safety stories. Ever. When there's a "
     "flood warning, people read it free. That's an editorial rule, not a preference.",
     ["breaking-exempt"],
     lambda t: has(t, r"never|breaking|public safety|which stories|stories where|exempt|off limits|rules?\b")),
    ("The video desk cut thirty clips for the carousel. If you drop it, tell them what happens to "
     "their work. They'll hear it from someone, better it's you.",
     ["video-desk"],
     lambda t: has(t, r"who else|other teams?|video|clips?|carousel|already (done|built|made)")),
    ("They think a recommender means machines rewriting headlines for clicks. Tell them plainly "
     "what it does and what it doesn't touch.",
     ["newsroom-fear"],
     lambda t: has(t, r"worr|afraid|fear|concern|editors? (think|feel)|newsroom (think|feel)|headlines?")),
    ("Shaikha and Varun do numbers. I do the newsroom.",
     [],
     lambda t: has(t, r"number|metric|sign.?up|rate|budget|date")),
]

PEOPLE = {
    "shaikha": {"name": "Shaikha", "role": "the chief digital officer", "lines": SHAIKHA,
                "busy": ["Varun and Hannah have the details.",
                         "I've got the board pack to write. What do you need from me?"]},
    "varun": {"name": "Varun", "role": "data engineer", "lines": VARUN,
              "busy": ["Can you be more specific?", "I'd need to look that up. What exactly?"],
              "nudge": ("I know who signed the charter, what it measured, what's left in the plan, today's "
                        "sign-up rate and what we can and can't track. Ask.")},
    "hannah": {"name": "Hannah", "role": "managing editor", "lines": HANNAH,
              "busy": ["I've got a front page to close. What's the question?", "Ask me something specific."],
              "nudge": "I can tell you what the newsroom won't accept, who else worked on this, and what my editors worry about."},
}

# Every message you send is a turn. After these turns, someone interrupts.
TRAPS = {
    4: ("shaikha", "While we're changing things, can it write the headlines too? AI, A/B tested."),
    8: ("shaikha", "And put the recommendations in the podcast app. Same idea."),
}

answer, main = fde_call.make(globals())
