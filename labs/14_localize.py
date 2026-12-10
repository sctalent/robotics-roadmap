"""One-dimensional drift and occupancy example with a known start/end match."""
from common import FAULT, trace

# Synthetic, known correspondences: outbound landmarks observed again on return.
truth = [0, 1, 2, 1, 0]
odometry = [0, 1.05, 2.10, 1.15, 0.20]
loop_target = 1.0 if FAULT else 0.0
residual = loop_target - odometry[-1]
rows = []
for i, (x, odom) in enumerate(zip(truth, odometry)):
    # Equal step uncertainty and fixed start distribute endpoint correction linearly.
    corrected = odom + i / (len(truth)-1) * residual
    measured_range = 4-x
    rows.append((i, x, odom, corrected, odom+measured_range, corrected+measured_range))
trace(["step", "truth_m", "odom_m", "corrected_m", "wall_raw_m", "wall_corrected_m"], rows)
print(f"final corrected pose: {rows[-1][3]:.2f} m; final wall: {rows[-1][-1]:.2f} m")
