# The shelf-gap tool, as it is

One shared tablet per store, on the wall by the stockroom door. Reporting one empty shelf:

| # | Screen | What the person does |
|---|---|---|
| 1 | `home` | taps "Report a gap" |
| 2 | `login` | types the store manager's PIN (the tablet locks after 60 seconds idle) |
| 3 | `aisle` | picks the aisle from a list |
| 4 | `scan` | scans the shelf label with the tablet camera |
| 5 | `qty` | taps how many facings are empty |
| 6 | `done` | sees "Sent" |

Every screen shown is logged as one event in `customer/data/events.csv`. A session that
reaches `done` is a report. The tablet language is set per store in
`customer/data/stores.csv`. All screen text is in `tool/strings.json`.
