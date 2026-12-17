# Appointment reminders: runbook

Operated by IT.

The reminder service texts every outpatient the afternoon before their appointment. It
runs on rmd-01 and sends through an SMS provider. Each `## ` section below is one thing
that can go wrong. In each, write **Detect:**, **Fix:** (numbered steps, commands in
backticks), **Call:** and **Switch off:**.

## Queue stuck

**Detect:** Run `reminderctl status`. The queue keeps growing and nothing is sent.

**Fix:**

1. Run `reminderctl worker restart`.
2. Check the logs.

**Call:** Contact IT if needed.

**Switch off:** `reminderctl pause`

## Disk full

**Detect:** `reminderctl status` shows disk /var at 100%.

**Fix:**

1. Free up space: `sudo rm -rf /var/log/reminders/*`
2. Run `reminderctl worker restart`.

**Call:** IT helpdesk, extension 4400.

**Switch off:** `reminderctl pause`

## SMS provider down

**Detect:** `reminderctl logs` is full of `503` errors from the provider.

**Fix:**

1. Send through the backup provider: `reminderctl provider use backup`

**Call:** The vendor.

**Switch off:** `reminderctl pause`

## Other problems

Restart the server. If that doesn't work, contact the vendor.

## Switch off

1. Run `reminderctl pause`.
2. When it's fixed, run `reminderctl resume`.
