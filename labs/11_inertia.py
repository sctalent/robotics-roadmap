"""A point payload adds m*r^2 to link inertia about the joint."""
from common import FAULT, trace

base_inertia, mass, radius, torque = 0.02, 0.5, 0.20, 0.40
inertia = base_inertia if FAULT else base_inertia + mass*radius**2
alpha = torque / inertia
rows = [(i/100, alpha*i/100, 0.5*alpha*(i/100)**2) for i in range(21)]
trace(["time_s", "omega_rad_s", "angle_rad"], rows)
print(f"acceleration: {alpha:.2f} rad/s^2; angle at 0.2 s: {rows[-1][2]:.3f} rad")
