"""
The stranger. Someone who has never seen rmd-01 opens your runbook at the worst moment
and does exactly what it says, in order. Nothing more.

It runs every `command` in backticks on a numbered step, against a pretend rmd-01 that is
broken one way. It can't read your mind and it doesn't skip steps that say "if". What you
do later (switching back once the provider is up) goes on its own line after the numbered
steps, so the stranger doesn't do it now.
"""
import re

CMD = re.compile(r"^(sudo\s+)?(reminderctl|rm|systemctl|service|reboot|kill|pkill|truncate)\b")


class Box:
    """A pretend rmd-01."""

    def __init__(self, fault, night=False):
        self.night = night
        self.worker, self.sending, self.provider_up, self.key_ok = "running", "on", True, True
        self.using, self.disk, self.queue = "primary", 41, 12
        self.dupes = self.logs_gone = self.exported = False
        self.was_off = False
        self.notes = []
        if fault == "queue":
            self.worker, self.queue = "hung", 640
        elif fault == "sms":
            self.provider_up, self.queue = False, 410
        elif fault == "key":
            self.key_ok, self.queue = False, 1210
        elif fault == "disk":
            self.disk, self.worker, self.queue = 100, "hung", 300

    def restart(self, checkpoint):
        if self.disk >= 100:
            self.notes.append("restart failed: no space left on device")
            return
        self.worker = "running"
        if not checkpoint:
            self.dupes = True

    def run(self, cmd):
        c = re.sub(r"\s+", " ", cmd.strip())
        c = re.sub(r"^sudo ", "", c)
        if re.match(r"rm |truncate ", c):
            if re.search(r"log|/var", c):
                self.logs_gone, self.disk = True, 20
            return
        if re.match(r"reboot|systemctl (restart|reboot)|service \S+ restart|kill|pkill", c):
            self.restart(False)
            return
        if not c.startswith("reminderctl"):
            return
        sub = c[len("reminderctl"):].strip()
        checkpoint = "--from-checkpoint" in sub
        if sub == "status" or re.match(r"logs( --tail \d+)?$", sub):
            return
        if sub == "logs rotate":
            self.disk = 55
        elif re.match(r"worker restart", sub):
            self.restart(checkpoint)
        elif sub == "provider use backup":
            self.using = "backup"
        elif sub == "provider use primary":
            self.using = "primary"
        elif sub == "key reload":
            # At 3am there's nobody to make a new key, so the vault still holds the old one.
            if not self.night:
                self.key_ok = True
            else:
                self.notes.append("key reload read the same expired key: nobody could make a new one at 3am")
        elif sub == "pause":
            self.sending, self.was_off = "paused", True
        elif re.match(r"resume", sub):
            self.sending = "on"
            if not checkpoint:
                self.dupes = True
        elif re.match(r"export --date tomorrow", sub):
            self.exported = True
        else:
            self.notes.append(f"`{cmd}` is not a reminderctl command")

    def sends(self):
        if self.worker != "running" or self.sending != "on":
            return False
        if self.using == "backup":
            return True
        return self.provider_up and self.key_ok

    def why_not(self):
        harm = []
        if self.dupes:
            harm.append("patients got today's reminders twice: a restart or resume without --from-checkpoint")
        if self.logs_gone:
            harm.append("the stranger deleted the send logs the Ministry audits")
        if harm:
            return "; and ".join(harm)
        bits = []
        if self.worker != "running":
            bits.append(f"worker still {self.worker}")
        if self.sending != "on":
            bits.append("sending still paused")
        if self.using == "primary" and not self.provider_up:
            bits.append("still sending through Sawt, which is down")
        if self.using == "primary" and not self.key_ok:
            bits.append("Sawt still rejects the key (401)")
        bits += self.notes
        return "after your steps nothing sends: " + "; ".join(bits or ["nothing changed"])


def follow(steps, fault, night=False):
    """Run the commands in the steps against a box broken by `fault`. Returns the box."""
    box = Box(fault, night)
    for line in steps:
        for cmd in re.findall(r"`([^`]+)`", line):
            if CMD.match(cmd.strip()):
                box.run(cmd)
    return box
