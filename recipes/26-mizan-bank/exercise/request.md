# Salary certificate parser: project plan

Retail Lending. Draft by Anjali's team.

## Why

Andrew's team keys in about 2,300 salary certificates a month by hand, about 11 minutes each. It's slow and it's
where mistakes come from. Jassim wants this live for the back-to-school loan campaign.

## What it does

Reads a salary certificate (PDF or phone photo), pulls out the employer, salary, joining
date and allowances, and fills the loan application.

## How we'll build it

We will build our own parser in Python with Tesseract for OCR, so we don't pay for another
licence. Trade Finance built something similar for letters of credit; we can look at their
code. Cards did salary slips too, but theirs is in Java. KYC Operations
has something for IDs, but it's tied to their onboarding system.

We can't wait for Platform. They are too slow and they turned Trade Finance down anyway.

## Timeline

- Weeks 1 to 4: OCR and templates for the top 20 employers
- Weeks 5 to 8: Arabic certificates
- Weeks 9 to 12: integration with the loan system, then pilot

## Team

Two engineers from Anjali's team, one quarter.
