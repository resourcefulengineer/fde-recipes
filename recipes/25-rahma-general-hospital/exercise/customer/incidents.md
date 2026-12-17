# Incidents, from our team's chat

Our notes from the ten months we ran it. Written for us, not for Rahma.

**12 May. Queue stuck.** Texts stopped at 16:20. `reminderctl status` showed the worker
`running` but the queue at 640 and climbing, oldest message 48 minutes, last sent 16:19.
The worker had hung on a bad phone number. Restarted it from the checkpoint. Fine by 17:00.

**3 July. Sawt down.** Every send failing. `reminderctl logs` full of `503 Service
Unavailable` from Sawt. Rang Sawt, they had an outage. Switched to Nida for the afternoon,
switched back at 21:00.

**14 March. Expired key.** Nobody noticed for two days. `reminderctl logs` showed `401
Unauthorized` on every send. The Sawt key expires every 90 days and nobody had the date.
Got a new key from Rahma, put it in the vault, reloaded. Then someone restarted the worker
as well, without the checkpoint. See the chat. Bad day.

**28 October. Disk full.** `reminderctl status` showed `/var 100%`. Worker hung because it
couldn't write the send log. Rotated the logs, restarted from the checkpoint.
