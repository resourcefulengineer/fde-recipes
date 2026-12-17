# Permit Desk: migration and identity plan

The demo ran on our cloud, our sign-in and an external model API. Production runs on
Sahab GovCloud, signs in through Hawiya, and has no outbound internet. This plan moves
every part of the demo, in dates, with a way back. It makes 1 March with no slack: the
security assessment is the long pole.

## Dependencies

Every part of the demo, from our stack sheet and Farhan's firewall logs.

| Part | Demo | Production |
|---|---|---|
| App | containers, Frankfurt | containers on Sahab |
| Sign-in | our identity provider, local accounts | Hawiya over SAML, see Identity |
| Model | external API, United States | an approved model on Sahab's GPU tenancy |
| Uploaded files | bucket, Frankfurt | Sahab object storage, in-country |
| Database | managed Postgres, Frankfurt | Postgres on Sahab, in-country |
| Error tracking | hosted service, United States | self-hosted on Sahab, request bodies scrubbed |
| Email to applicants | service in Ireland | Sahab's government mail relay |
| OCR | external API, United States | open OCR model on the same Sahab GPU |
| Fonts and scripts | public CDN | bundled and served from the app |
| Usage analytics | snippet, United States | removed, not needed |

The 40 sample applications from the demo, with national ID numbers, are deleted from our
Frankfurt bucket and database on 22 December. Farhan gets written confirmation.

## Data residency

Nothing leaves the country, and production has no outbound internet. In-country means
all of it: applicant names, national ID numbers, uploaded documents, checklist results,
application logs, error logs and backups. Backups go to a second Sahab region, not ours.

## Identity

- Officers and supervisors sign in through Hawiya over SAML 2.0. No local accounts, no
  passwords of our own.
- Roles come from Hawiya groups: `permit-officer` can review applications,
  `permit-supervisor` can also approve the missing-documents notice.
- Someone leaving the authority loses access when Hawiya removes them. Nothing to clean up
  on our side.

## Model hosting

- The model runs on Sahab's GPU tenancy. No external model calls.
- We use a model already on the council's approved list. Getting a new one approved takes
  a quarter, which misses the season.
- We re-run the demo's 40 applications on it before the assessment starts and show Wafa
  the results next to the demo's. If the checklists differ, she sees where.

## Dates

- **Tue 22 Dec:** demo data deleted from our cloud.
- **Thu 7 Jan:** architecture and this plan to Farhan. The six-week security assessment
  starts.
- **Thu 21 Jan:** Hawiya SAML working in staging, with test officer and supervisor groups.
- **Thu 28 Jan:** app, model, storage and database running on Sahab staging.
- **Thu 18 Feb:** assessment ends. Production deploy in the Thursday change window,
  22:00 to 02:00.
- **Sun 21 Feb to Thu 25 Feb:** Wafa's six officers use it alongside the paper checklist.
- **Thu 25 Feb:** go or no-go with Amal, Farhan and Wafa.
- **Mon 1 March:** permit season opens.

If the assessment slips, go-live slips with it. We don't go live without it.

## Rollback

- **Who decides:** Wafa.
- **When:** if a checklist is wrong on a real application, or the tool is down for more
  than 30 minutes in a working day.
- **What happens:** officers go back to the paper checklist on the current portal,
  within the same shift. The portal stays live all season, so there's nothing to restore.
- **Then:** we fix it in the next Thursday window, and Wafa decides when to switch back.

## Who runs it

Farhan's operations team, through the Sahab service desk, from 1 March.
