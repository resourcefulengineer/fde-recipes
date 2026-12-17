# Qanat Capital: AI Investment Platform, scope (draft v3)

<!--
This is the draft our account manager wrote straight after the call. It's yours now.
Turn it into a one-page scope that Sultan would sign and Edward wouldn't block.
Under 450 words. Check it with: python3 recipes.py 19 eval
-->

## Vision

Qanat Capital will become the most AI-forward investment firm in the Gulf. This platform
will transform how the deal team works, from the first look at a company to the exit, and
free analysts from manual work so they can focus on high-value thinking. Sultan was
excited about the possibilities on the call, and we want Qanat to feel that every idea
raised has a home in this project.

## In scope

Everything discussed on the call, so the client feels heard:

- Full IC memo generation: company overview, financials, market, investment thesis and risks
- Source references for figures where possible
- AI deal scoring: a buy or pass recommendation with a confidence score for the committee
- LP quarterly letters, drafted automatically from portfolio data
- Daily news monitoring of all portfolio companies, with alerts to the partners
- Two-way CRM integration: update the pipeline automatically when a memo is done
- Real estate memos, using the same engine
- Arabic and English throughout
- A chat interface so partners can ask questions about any deal
- Dashboards for the managing partner
- Any other use cases the partners identify during the project

## Approach

We will use the best available AI models through their APIs, so Qanat always gets the
latest capabilities without having to manage infrastructure. Documents will be uploaded
from the data room as needed. We will work in an agile way, with fortnightly demos to the
partners, and adapt the backlog to whatever the partners find most valuable at each demo.
All modules share one engine, so adding the real estate team, the LP letters and the
news monitoring costs very little once the memo module works. Where a team is not
sure what it needs yet, we will run a short workshop, capture the ideas in the backlog and
prioritise them with Sultan, so nothing raised in a meeting is ever lost or turned away.

## Deliverables

- A web platform for the whole firm, with single sign-on
- Memo, letter, scoring, news, CRM and real estate modules
- A prompt library the partners can extend themselves
- Training sessions for every team, in Arabic and English
- A monthly AI roadmap review with Sultan, to decide what to add next
- Documentation and a support model for after go-live

## Timeline

- Weeks 1 to 2: discovery and design workshops with each team
- Weeks 3 to 8: build all modules in parallel
- Weeks 9 to 10: testing and training
- Phase 2: further features, integrations, etc. (TBD)

## Success

Analysts currently take about 6 working days to get a first draft together. The platform
will significantly improve analyst productivity and efficiency across the firm, and
position Qanat as a leader in AI adoption among Gulf investment firms.

## Owner

TBD. IT or the vendor, to be confirmed after go-live.

## Risks

- Scope may grow as new ideas come up. We will stay flexible and say yes where we can.
- Partners may be too busy for demos. We will record them.
