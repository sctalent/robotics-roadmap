"""Model a timestamping firmware stream and detect a missing sample."""
from common import FAULT, trace

times = list(range(0, 101, 10))
if FAULT:
    times.remove(50)
gaps = [b-a for a,b in zip(times, times[1:])]
trace(["arrival_ms", "gap_ms"], zip(times[1:], gaps))
print("largest gap (ms):", max(gaps))
print("gaps exceeding 15 ms:", sum(dt > 15 for dt in gaps))
