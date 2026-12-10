"""Inspect a recorded range stream, then isolate gyro drift on a stationary fixture."""
from common import FAULT, records, trace

front = [float(row["front"]) for row in records("wall.csv")[:100]]
bias_deg_s = 0.5 if FAULT else 0.0
rows = [(t, t*bias_deg_s) for t in range(21)]
trace(["time_s", "stationary_estimated_yaw_deg"], rows)
print(f"measured ultrasound, first 100 front-sector minima: {min(front):.3f} to {max(front):.3f} m")
print(f"stationary gyro model, final yaw error: {rows[-1][1]:.1f} degrees")

imu = records("imu.csv")
yaw = 0
for a, b in zip(imu, imu[1:]):
    dt = float(b["Time (s)"]) - float(a["Time (s)"])
    yaw += float(a["Gyroscope Z (deg/s)"]) * dt
print(f"recorded IMU, integrated z-rate over excerpt: {yaw:.3f} degrees")
