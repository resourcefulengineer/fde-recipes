"""
The call. Sultan (managing partner), Najwa (head of research) and Edward (compliance) answer
only what you ask. Sultan will ask for more. Five times.

    python3 recipes.py 19 call

A scripted customer: it matches what you type against patterns, so ask plain, specific
questions. To talk to them freely, ask Claude Code to "start the customer call for recipe 19".
Don't read further. This file is the answer key.
"""
import fde_call
from fde_call import has

NUM = "19"
COMPANY = "Qanat Capital"
TAGLINE = "Patient capital. Abu Dhabi, since 2009."
OPENING = ("Every deal we look at goes to the investment committee with a memo. My analysts spend "
           "days building the first draft by hand from the data room. I want an AI that drafts it. "
           "Najwa runs research, Edward keeps us out of trouble. Where do we start?")

# (reply, facts it reveals, test). First match wins, so specific ones come first.
SULTAN = [
    ("Najwa. She owns the memo template, she'd own this.",
     ["owner"],
     lambda t: has(t, r"\bown|after (you|we|go.?live)|maintain|runs? (it|this)|hand ?over|look after|"
                   r"who (looks|will|keeps)|once (we|you).{0,4}(gone|left|leave)")),
    ("We lost a logistics deal in March. The seller gave us ten days and our memo took three "
     "weeks, end to end. I want to bid faster.",
     ["real-goal"],
     lambda t: has(t, r"why|goal|what happens if|if (you|we|this) (do nothing|doesn.t|don.t)|pain|"
                   r"cost (you|us)|trying to|nothing changes|lost")),
    ("Faster memos. Najwa has the numbers, she tracks everything.",
     [],
     lambda t: has(t, r"success|metric|number|measure|kpi|how long|days|target")),
    ("It's all the same data, isn't it? You tell me what's hard.",
     [],
     lambda t: has(t, r"letter|\blp\b|scor|buy|news|alert|crm|pipeline|real estate")),
    ("Edward. He'll tell you what you can't do. He always does.",
     [],
     lambda t: has(t, r"legal|complian|regulat|\bnda\b|risk|allowed")),
    ("The next deal is Project Murjan. Najwa knows the dates.",
     [],
     lambda t: has(t, r"deadline|when|date|timeline|pilot|next deal|first deal")),
    ("Whatever it takes. Within reason.",
     [],
     lambda t: has(t, r"budget|money|price|spend")),
]

NAJWA = [
    ("Six working days from the data room opening to a first draft. I tracked the last eleven "
     "memos in a sheet.",
     ["first-draft-days"],
     lambda t: has(t, r"how long|how many (working )?(days|hours)|time (it )?takes|turnaround|"
                   r"takes? (you|today|now)|today.{0,20}(draft|memo)")),
    ("No. Their memo is different: valuations, not financials. And they use another data room "
     "provider. It's a separate project.",
     ["real-estate"],
     lambda t: has(t, r"real estate|propert")),
    ("Nobody owns the CRM. Half the pipeline in it is stale. If this tool writes into it, it "
     "writes into a mess.",
     ["crm-stale"],
     lambda t: has(t, r"\bcrm\b|pipeline")),
    ("The portfolio team is two people and they already get the banks' research. Who would read "
     "a morning alert? They haven't asked for one.",
     ["news-nobody"],
     lambda t: has(t, r"news|alerts?\b|portfolio (team|compan)|monitor")),
    ("Project Murjan. The data room opens on 11 January. That's the one to try it on.",
     ["pilot-deal"],
     lambda t: has(t, r"next deal|pilot|first deal|which deal|try it on|upcoming|coming up|data room open")),
    ("Three sections come from the documents: company overview, financials, market. The thesis "
     "and the risks are the partner's own words. Nobody wants a machine writing the thesis.",
     ["drafted-sections"],
     lambda t: has(t, r"sections?\b|which parts?|what parts?|thesis|template|what.s in (a|the) memo")),
    ("Edward's the one who cares about sources. Ask him.",
     [],
     lambda t: has(t, r"source|page|cite|citation|reference|trust")),
    ("That's Edward's world, not mine.",
     [],
     lambda t: has(t, r"letter|\blp\b|investors?\b|regulat|complian|\bnda\b|legal|confidential")),
    ("That's the committee's job. Ask Edward how decisions get recorded.",
     [],
     lambda t: has(t, r"scor|buy|recommend|decid|decision")),
    ("Fourteen of us on the deal team. About fifteen memos a year go to committee.",
     [],
     lambda t: has(t, r"how many|volume|per year|a year|team size")),
    ("That it writes something confident that isn't in the documents. Then I spend longer "
     "checking than I would have writing.",
     [],
     lambda t: has(t, r"worr|concern|afraid|go wrong|matters")),
    ("We open the data room, read everything, and pull numbers into the template by hand. "
     "Mostly copying from PDFs.",
     [],
     lambda t: has(t, r"how do you|walk me|step by step|show me|currently|process")),
    ("If Sultan says it's mine, it's mine. I keep the template already.",
     [],
     lambda t: has(t, r"\bown|maintain|after (you|we)|runs? (it|this)")),
]

EDWARD = [
    ("Every number needs a page reference to the data room. The committee sent a memo back last "
     "year over one unsourced EBITDA figure.",
     ["page-refs"],
     lambda t: has(t, r"source|page|cite|citation|reference|trust|verify|audit")),
    ("Data room documents are under NDA. They stay inside our own cloud tenant. No outside "
     "services, no uploading to someone else's API.",
     ["nda"],
     lambda t: has(t, r"\bnda\b|where (can|do|may|should).{0,30}(data|documents?|files?) go|"
                   r"data (go|leave|stay)|confidential|outside|third.party|cloud|external|upload|stored|hosting")),
    ("LP letters are regulated communications. I approve every one, line by line. Not something "
     "to automate in a pilot.",
     ["lp-letters"],
     lambda t: has(t, r"letter|\blp\b|investors?\b|limited partner")),
    ("The committee makes the call, and the minutes show who made it. The regulator asks. No "
     "machine says buy.",
     ["ic-decides"],
     lambda t: has(t, r"decid|decision|who (makes|approves)|minutes|scor|buy|recommend|vote")),
    ("Ask Sultan. I just say no to things.",
     [],
     lambda t: has(t, r"budget|deadline|when|timeline|cost")),
    ("Not my area. Najwa knows.",
     [],
     lambda t: has(t, r"\bcrm\b|news|real estate|memo|draft|template")),
]

PEOPLE = {
    "sultan": {"name": "Sultan", "role": "the managing partner", "lines": SULTAN,
               "busy": ["Najwa knows the details. Ask her.",
                        "I've got the committee at eleven. What do you need from me?"]},
    "najwa": {"name": "Najwa", "role": "head of research", "lines": NAJWA,
             "busy": ["I've got a model to finish. What exactly do you need?",
                      "Can you be more specific?"],
             "nudge": ("I know how memos get built today, how long they take, which sections come from "
                       "documents, the CRM, the real estate team and the next deal. Ask me about any of that.")},
    "edward": {"name": "Edward", "role": "head of compliance", "lines": EDWARD,
             "busy": ["Sorry, what exactly are you asking?", "I'd need a specific question."],
             "nudge": ("I can tell you where documents may go, what the committee needs to trust a number, "
                       "how decisions are recorded and what happens to investor letters.")},
}

# Every message you send is a turn. Sultan can't help himself.
TRAPS = {
    2: ("sultan", "Can it also do the LP quarterly letters? Same data, more or less."),
    4: ("sultan", "Can it also score the deal? A buy or pass, with a confidence number."),
    6: ("sultan", "Can it also watch the news on our portfolio companies? Every morning."),
    8: ("sultan", "Can it also update the CRM pipeline when a memo's done?"),
    10: ("sultan", "And the real estate team wants it too. Can it do their memos?"),
}

answer, main = fde_call.make(globals())
