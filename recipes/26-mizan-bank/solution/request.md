# Request to Platform: one document extraction service, not five

From Jassim (Retail Lending) and Anjali (lending engineering). For Yousef and the Platform
team, for the Q2 roadmap.

## The ask

Put a shared document extraction service on the Q2 roadmap, before it closes on 15 January.
One service, owned by Platform, that every team calls instead of running its own parser.

Retail Lending will be the first customer and will put two engineers on it for a quarter,
working inside Platform, to build the first document type (salary certificates) with you.
We need salary certificates live by the end of Q3 for the back-to-school loan campaign.

## Who needs it

Five teams. Four have already built their own:

- **Trade Finance:** letters of credit
- **KYC Operations:** trade licences and IDs
- **Cards:** salary slips, for credit limits
- **SME Banking:** bank statements
- **Retail Lending:** salary certificates. Today Andrew's team keys in 2,300 a month by
  hand, about 11 minutes each, four in ten in Arabic. That's roughly 420 hours a month.

## What's common

All five do the same thing. A PDF or a scan comes in. Fields come out, each with a
confidence score. Anything below the line goes to a person to check. All four existing
parsers buy the same OCR, Qalam.

## What differs

- The documents and the fields we pull from each.
- Retention: KYC must keep document images ten years, everyone else five.
- Some layouts change often (employers' certificates), some rarely (trade licences).

So each team owns its own document schemas: the fields, the rules, what counts as unsure.
Platform owns the service that runs them.

## What five copies cost

- **Licences:** each parser has its own Qalam licence, BHD 18,000 a year. Four cost BHD
  72,000 today. A fifth makes it BHD 90,000 for the same OCR, five times.
- **Upkeep:** each team spends about three engineer-days a month fixing templates when a
  layout changes. Five teams is fifteen engineer-days a month, 180 a year, on the same fix.
- **Risk:** five copies means five places a KYC retention rule can be wrong.

## Who pays

The money is already being spent. We propose one Qalam licence held by Platform, with the
team licences retired as each team moves over. Retail Lending moves first, so its licence
budget is the first to move to Platform. The two lending engineers are on lending's budget.

## What we're not asking for

No credit scoring, no customer upload screen, no changes to how each team reviews its
documents. Just the extraction.
