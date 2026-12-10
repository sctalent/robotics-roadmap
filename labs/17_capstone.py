"""Paired simulated 1D endpoint trials; reference truth is withheld from estimators."""
from common import FAULT, trace
from statistics import mean, stdev
from random import Random

rows = []
for seed in range(10):
    rng = Random(seed)
    truth, odom, fused = 0.0, 0.0, 0.0
    for tick in range(1, 21):
        truth += 0.1
        increment = 0.105 + rng.uniform(-0.005, 0.005)
        odom += increment
        fused += increment
        if tick % 5 == 0 and tick != 15:
            observation = truth + rng.uniform(-0.015, 0.015) + (0.2 if FAULT else 0)
            fused += 0.7*(observation-fused)
    rows.append((seed, abs(odom-truth), abs(fused-truth)))
trace(["seed", "odometry_error_m", "fused_error_m"], rows)
gains = [o-f for _,o,f in rows]
print(f"mean paired error reduction: {mean(gains):.4f} m; sample SD: {stdev(gains):.4f} m")
