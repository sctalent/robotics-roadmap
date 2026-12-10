"""Inject an observation outage; evaluate a watchdog on a fixed control tick."""
from common import FAULT, trace

timeout = 100 if FAULT else 30
received = {0, 10, 20, 90, 100}
last = 0
rows = []
for t in range(0, 101, 10):
    if t in received:
        last = t
    rows.append((t, t-last, int(t-last <= timeout)))
trace(["tick_ms", "age_ms", "drive_enabled"], rows)
print("disabled at (ms):", [t for t, age, enabled in rows if not enabled])
