"""One-nearest-neighbour action imitation on recorded ultrasound sectors."""
from collections import Counter
from common import FAULT, records, trace

rows = records("wall.csv")
def features(row):
    return [float(row[k]) for k in ("front", "left", "right", "back")]

training = [(features(r), r["action"]) for r in rows[:2000:5]]
test = rows[:2000:25] if FAULT else rows[3000:5000:25]
baseline = Counter(label for _, label in training).most_common(1)[0][0]
predictions = []
for row in test:
    sample = features(row)
    _, predicted = min(training, key=lambda pair: sum((a-b)**2 for a,b in zip(sample,pair[0])))
    predictions.append((row["action"], baseline, predicted))
trace(["recorded_action", "majority_action", "learned_action"], predictions)
print("correct labels /", len(test), "baseline:", sum(y == b for y,b,p in predictions),
      "learned:", sum(y == p for y,b,p in predictions))
