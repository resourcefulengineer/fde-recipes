# Appointment reminders: runbook

The reminder service texts every outpatient at 4pm the afternoon before their appointment,
about 1,400 a day. It runs on rmd-01 and sends through Sawt Messaging. Run every command
below on rmd-01. You need to be in the `reminders` group (Sanjay and Noor are).

Two rules that matter more than anything else here:

- **Never restart or resume without `--from-checkpoint`.** Without it, every patient gets
  today's reminders again. In March some got five.
- **Never delete anything under /var/log/reminders.** The Ministry audits those send logs
  and we keep a year of them.

## Owner

- **Owner: Sanjay**, IT systems administrator. Desk extension 4417, mobile +968-91-000-0412.
- **Backup: Noor**, IT. Desk extension 4418, mobile +968-92-000-0388.
- Whoever is on call that week handles it first. Desk extensions don't ring after 3pm: out
  of hours, use the mobiles.
- **Clinic side: Shamma**, outpatient clinic coordinator. Tell her whenever texts stop.

## Daily check

Every working day at **13:00**, three hours before the 4pm send, the person on call runs
`reminderctl status`. Healthy looks like: worker `running`, sending `on`, provider
`sawt ok`, queue under 100, disk /var under 80%.

If anything else shows, find it below. If disk /var is over 80%, run `reminderctl logs rotate` now.

## Queue stuck

**Detect:** `reminderctl status` shows the worker `running` but the queue climbing (hundreds),
oldest message over 15 minutes, and last sent time not moving.

**Fix:**

1. Run `reminderctl status` and note the queue number.
2. Run `reminderctl worker restart --from-checkpoint`.
3. Wait two minutes. Run `reminderctl status` again. The queue should be falling.

**Call:** If the queue isn't falling after step 3, call Sanjay (mobile +968-91-000-0412),
or Noor (mobile +968-92-000-0388) on her on-call week.

**Switch off:** If it's after 5pm and still stuck, follow Switch off below so Shamma's team
can phone patients tonight.

## SMS provider down

**Detect:** `reminderctl logs --tail 50` shows `503 Service Unavailable` on every send.
`reminderctl status` shows provider `sawt` not ok.

**Fix:**

1. Run `reminderctl provider use backup`. This sends through Nida, which is slower and costs
   three times as much per message, so it's for outages only.
2. Run `reminderctl status`. The queue should start falling within five minutes.
3. Call Sawt (below) and ask when they'll be back.

**Afterwards:** when Sawt confirm they're back, run `reminderctl provider use primary`.

**Call:** Sawt Messaging support desk, +968-2400-0150, Sunday to Thursday, 8 to 4. Out of
hours and weekends: Sawt's 24-hour network desk, +968-2400-0199. Tell Latifa in procurement
(extension 2210) the next working day: the backup bills separately.

**Switch off:** If Nida is failing too, follow Switch off below.

## Expired key

**Detect:** `reminderctl logs --tail 50` shows `401 Unauthorized` on every send. The Sawt key
lasts 90 days. Write the next expiry date here when you renew it: ____.

**Fix:**

1. Run `reminderctl provider use backup` so patients get tonight's texts while you get a new key.
2. Ask Latifa in procurement for a new Sawt API key. Only she can make one, in Sawt's portal.
3. Sanjay puts the new key in the vault entry `SMS-Sawt-API`.
4. Run `reminderctl key reload`.

**Afterwards:** once `reminderctl key reload` is done, run `reminderctl provider use primary`,
then `reminderctl logs --tail 20`. You should see no more 401s.

**Call:** Latifa, procurement, extension 2210, working hours only. Out of hours, leave it on
the backup and call Sanjay (mobile +968-91-000-0412) or Noor (mobile +968-92-000-0388) so
the key is renewed first thing.

**Switch off:** Only if the backup fails too. Follow Switch off below.

## Disk full

**Detect:** `reminderctl status` shows disk /var at 100%. The worker hangs because it can't
write the send log, so the queue climbs too.

**Fix:**

1. Run `reminderctl logs rotate`. It moves old send logs to the archive share. It deletes
   nothing. Do not use `rm`.
2. Run `reminderctl status`. Disk /var should be well under 100%.
3. Run `reminderctl worker restart --from-checkpoint`.

**Call:** If disk is still full after step 2, call Sanjay (mobile +968-91-000-0412) or Noor
(mobile +968-92-000-0388). Don't delete anything to make room.

**Switch off:** If it can't be fixed by 5pm, follow Switch off below.

## Switch off

Use this when it can't be fixed before patients need their texts, or if it ever sends
something wrong.

1. Run `reminderctl pause`. Nothing is lost. Messages wait in the queue.
2. Run `reminderctl export --date tomorrow`. The CSV lands on the clinic share.
3. Call Shamma, outpatient clinic coordinator. Her team phones tomorrow's patients from the
   CSV: procedure patients and first visits first. Six people manage about 300 calls in an
   afternoon, so the rest may not get a call.
4. When it's fixed, run `reminderctl resume --from-checkpoint`. Never plain `resume`.
5. Run `reminderctl status` and tell Shamma it's back on.
