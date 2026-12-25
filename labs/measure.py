"""Turn your own recordings into honest numbers. Standard library only.

  python3 measure.py demo                     write small example files to try the commands on
  python3 measure.py error    range.csv       columns: truth,measured      -> offset, spread, worst case
  python3 measure.py timing   stamps.csv      columns: stamp[,received]    -> rate, gaps, age (seconds)
  python3 measure.py step     step.csv 2.0    columns: time,value          -> the four step-response numbers
  python3 measure.py path     path.csv        columns: x,y,true_x,true_y   -> trajectory error and drift
  python3 measure.py success  16 20 [11 20]   successes and trials         -> 95% interval, or a comparison

The first line of each file must hold the column names. Extra columns are ignored.
"""
import csv
import math
import random
import statistics as st
import sys


def load(name, *columns):
    with open(name, newline="") as stream:
        rows = list(csv.DictReader(stream))
    missing = [c for c in columns if not rows or c not in rows[0]]
    if missing:
        sys.exit(f"{name}: no rows, or missing column(s): {', '.join(missing)}")
    return rows, [[float(row[c]) for row in rows] for c in columns]


def percentile(values, q):
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(q * len(ordered)))]


def error(name):
    _, (truth, measured) = load(name, "truth", "measured")
    print("truth     n   offset   spread    worst")
    for level in sorted(set(truth)):
        e = [m - t for t, m in zip(truth, measured) if t == level]
        spread = st.stdev(e) if len(e) > 1 else 0.0
        print(f"{level:5g} {len(e):5d} {st.mean(e):8.4f} {spread:8.4f} {max(e, key=abs):8.4f}")
    e = [m - t for t, m in zip(truth, measured)]
    print(f"all together: RMS error {math.sqrt(st.mean([x * x for x in e])):.4f} (same unit as the file)")


def timing(name):
    rows, (stamps,) = load(name, "stamp")
    gaps = [(b - a) * 1000 for a, b in zip(stamps, stamps[1:])]
    if not gaps or stamps[-1] <= stamps[0]:
        sys.exit("need at least two stamps that move forward")
    usual = st.median(gaps)
    lost = sum(max(0, round(g / usual) - 1) for g in gaps) if usual > 0 else 0
    print(f"{len(stamps)} messages, {len(gaps) / (stamps[-1] - stamps[0]):.1f} per second")
    print(f"gap (ms): usual {usual:.1f}  p95 {percentile(gaps, .95):.1f}  p99 {percentile(gaps, .99):.1f}  longest {max(gaps):.1f}")
    print(f"probably missing: {lost}   out of order: {sum(g < 0 for g in gaps)}")
    if "received" in rows[0]:
        age = [(float(r["received"]) - s) * 1000 for r, s in zip(rows, stamps)]
        print(f"age (ms): p50 {percentile(age, .5):.1f}  p95 {percentile(age, .95):.1f}  p99 {percentile(age, .99):.1f}")
        if min(age) < 0 or percentile(age, .5) > 3.6e6:
            print("impossible age: the two clocks differ, or only one side uses simulated or replayed time")


def step(name, target):
    _, (time, value) = load(name, "time", "value")
    start, goal = value[0], float(target)
    size = goal - start
    if not size:
        sys.exit("the target equals the first value: there is no step to measure")
    done = [(v - start) / size for v in value]                  # 0 at the start, 1 at the target
    first = lambda level: next((t for t, d in zip(time, done) if d >= level), None)
    tail = done[-max(1, len(done) // 10):]
    outside = [i for i, d in enumerate(done) if abs(d - 1) > 0.05]
    lo, hi = first(0.1), first(0.9)
    print("rise time 10-90%:", "never reached 90%" if hi is None else f"{hi - lo:.3f} s")
    print(f"overshoot: {max(0.0, max(done) - 1) * 100:.1f}%")
    print("settled within 5%:", f"after {time[outside[-1] + 1] - time[0]:.3f} s" if outside and outside[-1] + 1 < len(time)
          else "from the start" if not outside else "not in this recording")
    print(f"steady error: {(1 - st.mean(tail)) * size:.4f} (average of the last tenth)")


def path(name):
    _, (x, y, tx, ty) = load(name, "x", "y", "true_x", "true_y")
    e = [math.hypot(a - c, b - d) for a, b, c, d in zip(x, y, tx, ty)]
    length = sum(math.hypot(tx[i + 1] - tx[i], ty[i + 1] - ty[i]) for i in range(len(tx) - 1))
    print(f"path length {length:.2f} m, RMS error {math.sqrt(st.mean([v * v for v in e])):.3f} m, worst {max(e):.3f} m")
    print(f"error at the end {e[-1]:.3f} m" + (f" = {100 * e[-1] / length:.1f}% of the distance" if length else ""))


def interval(k, n):
    """Wilson 95% interval: still sensible for few trials and for 0 or 100%."""
    z, p = 1.96, k / n
    middle = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, middle - half), min(1.0, middle + half)


def success(*numbers):
    pairs = [(int(numbers[i]), int(numbers[i + 1])) for i in range(0, len(numbers), 2)]
    for k, n in pairs:
        if not 0 <= k <= n or n == 0:
            sys.exit("give successes and then trials, for example: 16 20")
        lo, hi = interval(k, n)
        print(f"{k} of {n}: {100 * k / n:.0f}%, true rate probably between {100 * lo:.0f}% and {100 * hi:.0f}%")
    if len(pairs) == 2:
        (a, m), (b, n) = pairs
        low = high = 0
        rate, rng = (a + b) / (m + n), random.Random(0)         # if both were equally good ...
        for _ in range(4000):
            d = sum(rng.random() < rate for _ in range(m)) / m - sum(rng.random() < rate for _ in range(n)) / n
            low += d <= -abs(a / m - b / n) + 1e-12
            high += d >= abs(a / m - b / n) - 1e-12
        chance = min(1.0, (low + high) / 4000)
        print(f"a difference this big happens by luck in about {100 * chance:.0f}% of such comparisons:",
              "probably real" if chance < 0.05 else "not proven, run more trials")


def demo():
    rng = random.Random(4)
    def write(name, columns, rows):
        with open(name, "w", newline="") as stream:
            out = csv.writer(stream)
            out.writerow(columns)
            out.writerows([[round(v, 5) for v in row] for row in rows])
        print("wrote", name)
    write("demo-range.csv", ["truth", "measured"], [(d, d + 0.02 + rng.gauss(0, 0.004 * d)) for d in (1, 3, 5) for _ in range(50)])
    stamps = [i * 0.033 for i in range(300) if i % 60 != 59]
    write("demo-stamps.csv", ["stamp", "received"], [(t, t + 0.045 + abs(rng.gauss(0, 0.006))) for t in stamps])
    v, i_sum, rows = 0.0, 0.0, []
    for k in range(300):
        rows.append((k * 0.01, v))
        i_sum += (2.0 - v) * 0.01
        v += (2.0 * (0.2 * (2.0 - v) + 6.0 * i_sum) - v) / 0.15 * 0.01
    write("demo-step.csv", ["time", "value"], rows)
    true = [(3 * math.cos(a / 50), 3 * math.sin(a / 50)) for a in range(315)]
    write("demo-path.csv", ["x", "y", "true_x", "true_y"], [(x * (1 + k / 6000), y + k / 1500, x, y) for k, (x, y) in enumerate(true)])


COMMANDS = {"error": (error, 1), "timing": (timing, 1), "step": (step, 2), "path": (path, 1), "demo": (demo, 0)}
if __name__ == "__main__":
    name, args = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if name == "success" and len(args) in (2, 4):
        success(*args)
    elif name in COMMANDS and len(args) == COMMANDS[name][1]:
        COMMANDS[name][0](*args)
    else:
        sys.exit(__doc__)
