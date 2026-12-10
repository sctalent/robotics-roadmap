"""Rectified pinhole camera, fronto-parallel 0.10 m marker."""
from common import FAULT, trace

focal = 400
rows = []
for truth, width_px in [(1.0, 40), (2.0, 20), (4.0, 10)]:
    observed = width_px - 2 if FAULT else width_px
    depth = focal*0.10/observed
    rows.append((truth, observed, depth, depth-truth))
trace(["truth_m", "width_px", "depth_m", "error_m"], rows)
print("depth error (m):", [round(row[-1], 3) for row in rows])
