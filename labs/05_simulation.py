"""Compare a simplified wheel encoder model with independent world displacement."""
from common import FAULT, trace

rows = []
for step in range(11):
    t = step * 0.1
    wheel_distance = 0.5 * t
    world_distance = wheel_distance * (0.8 if FAULT else 1.0)
    rows.append((t, wheel_distance, world_distance))
trace(["time_s", "odom_m", "truth_m"], rows)
print(f"final odometry error: {rows[-1][1] - rows[-1][2]:.3f} m")

from common import records
live = records("live-drive.csv")
print(f"recorded Gazebo odometry: {float(live[-1]['wheel_x_m']):.3f} m")
