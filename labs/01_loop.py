"""Separate a controller command from an encoder observation."""
from common import FAULT, records, trace

rows = []
for sample in records("wall.csv")[:100]:
    distance = float(sample["front"])
    command = int(distance >= 1.5)
    # Teaching actuator model: a stuck drive ignores a zero command.
    observed = 0.2 if command or FAULT else 0.0
    rows.append((distance, command, observed))
trace(["front_m", "command", "simulated_speed_m_s"], rows)
print("stop requests:", sum(cmd == 0 for _, cmd, _ in rows))
print("motion during requested stops:", sum(cmd == 0 and v > 0 for _, cmd, v in rows))
