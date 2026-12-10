"""Forward Euler model: dv/dt = (u - v - load)/tau, u = clip(Kp*(1-v))."""
from common import FAULT, trace

gain, load, limit, dt, tau = 2, 0.2, 0.45 if FAULT else 1.5, 0.02, 0.4
speed = 0.0
rows = []
for tick in range(151):
    command = max(-limit, min(limit, gain*(1-speed)))
    rows.append((tick*dt, speed, command))
    speed += dt*(command-speed-load)/tau
trace(["time_s", "speed_m_s", "command_equivalent_m_s"], rows)
print(f"speed at 3 s: {rows[-1][1]:.3f} m/s; command: {rows[-1][2]:.3f} m/s equivalent")
