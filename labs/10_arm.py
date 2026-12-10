"""Two-link planar forward kinematics; elbow angle is relative to link one."""
from common import FAULT, trace
from math import sin, cos, radians

rows = []
for elbow_deg in range(-90, 91, 15):
    shoulder = radians(30)
    elbow = radians(elbow_deg)
    distal = elbow if FAULT else shoulder + elbow
    x = 0.30 * (cos(shoulder) + cos(distal))
    y = 0.30 * (sin(shoulder) + sin(distal))
    rows.append((elbow_deg, x, y))
trace(["elbow_deg", "x_m", "y_m"], rows)
print(f"elbow 90 deg: ({rows[-1][1]:.3f}, {rows[-1][2]:.3f}) m")
