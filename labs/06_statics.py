"""Gravity acts vertically; measure horizontal moment arms."""
from math import cos, radians
from common import FAULT, trace

rows = []
for angle in (0, 30, 60, 90):
    projection = 1 if FAULT else cos(radians(angle))
    payload = 10 * 0.20 * projection
    link = 2 * 0.10 * projection
    rows.append((angle, payload + link))
trace(["elevation_deg", "holding_torque_Nm"], rows)
print("holding torque (N m):", [round(t, 3) for _, t in rows])
