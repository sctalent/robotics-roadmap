"""Signed displacement from consecutive absolute encoder counts."""
from common import FAULT, trace

counts = [300, 550, 550, 500]
rows = []
for before, after in zip(counts, counts[1:]):
    delta = after - before
    distance = (abs(delta) if FAULT else delta) * 0.20 / 100
    rows.append((delta, distance))
trace(["counts", "distance_m"], rows)
print("segment distances (m):", [round(d, 3) for _, d in rows])
