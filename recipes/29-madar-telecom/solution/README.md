# simrecon

Finds SIMs that are active on the network but not billed (lost revenue), and SIMs that are
billed but not active (a complaint waiting to happen).

**Owner:** Muna, revenue assurance. **Backup:** Fahad.

## When

The first working day of every month, with the billing and network exports from the night
before. Use the 1st as the report date.

## How to run it

Python 3.9 or later. Nothing to install. In a terminal, in this folder:

```
python simrecon.py --billing billing.csv --network network.csv --date 2026-12-01 --out reports
```

It writes `reports\recon_20261201.csv` and prints how many issues it found. `--out` is
optional; it defaults to the `RECON_OUT` environment variable, then to a `reports` folder
here.

## Don't change the report

Finance's month-end macro reads the report by column position: msisdn, issue, plan,
network_status, activated, then a TOTAL line. Change the format, even the order of the
columns, and month-end breaks. If finance want something new, add a second file.

## What it ignores

SIMs activated in the 48 hours before the report date. They haven't reached billing yet.
The 48 is `LAG_HOURS` at the top of `simrecon.py`.

## If it breaks

- A crash on a strange first character: the billing export came out of Excel. It handles
  that already, so tell Fahad if you see it.
- Thousands of ACTIVE_NOT_BILLED at once: the billing export is probably partial. Ask
  billing operations for a fresh one before sending anything to finance.

## Checking a change

Before changing anything, run it on last month's exports with the old copy and the new one
and compare the two reports. They must be identical.
