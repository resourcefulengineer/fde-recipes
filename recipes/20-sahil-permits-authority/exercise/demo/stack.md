# Permit Desk demo: what it runs on

Written by our team for the demo to the minister's office on 3 December. This is our
side's setup, not Sahil's. Everything here worked, and everything here is ours.

| Part | What the demo used | Where it runs |
|---|---|---|
| App | containers on our cloud account | Frankfurt |
| Sign-in | our identity provider, email and password accounts we created for the demo | Frankfurt |
| Model | an external model API, hosted model `large-2` | United States |
| Uploaded files | an object storage bucket on our cloud account | Frankfurt |
| Database | managed Postgres on our cloud account: applications, checklist results | Frankfurt |
| Error tracking | a hosted error monitoring service, every exception with its request | United States |
| Email | a transactional email service, sends "your application is missing X" to applicants | Ireland |
| OCR | an external OCR API, for scanned PDFs and phone photos of documents | United States |
| Fonts and scripts | loaded from a public CDN in the page | worldwide |
| Usage analytics | a product analytics snippet in the page, records clicks and page views | United States |

## How a request flows

1. An officer signs in on our sign-in page.
2. They open an application. The app pulls its uploaded files from the bucket.
3. Scanned files go to the OCR API. The text goes to the model API with the checklist.
4. The model returns what's missing. The app saves it to the database.
5. The officer clicks "notify". The email service sends the applicant the list.

## Notes from the demo

- Model calls took about 4 seconds each. One application makes 3 to 6 calls.
- The demo used 40 sample applications from Wafa's team, real ones, with national ID
  numbers in them. They are still in the Frankfurt bucket.
