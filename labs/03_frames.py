"""Map a one-metre forward return into the base frame."""
from common import FAULT, trace
from math import cos, sin, radians

rows = []
for yaw in (0, 30, 60, 90):
    angle = radians(yaw)
    x = 0.20 + cos(angle)
    y = sin(angle)
    if FAULT:  # Translated in the rotating frame.
        x, y = 1.20 * cos(angle), 1.20 * sin(angle)
    rows.append((yaw, x, y))
trace(["yaw_deg", "base_x_m", "base_y_m"], rows)
print("at 90 degrees (m):", tuple(round(v, 3) for v in rows[-1][1:]))
