"""Small utilities shared by the standalone course experiments."""
import csv
import sys
from pathlib import Path

DATA = Path(__file__).parent / "data"
FAULT = "--fault" in sys.argv

def records(name):
    with (DATA / name).open(newline="") as stream:
        return list(csv.DictReader(stream))

def trace(columns, rows):
    """Write a plot-ready table to the current working directory."""
    output = Path(Path(sys.argv[0]).stem + "-trace.csv")
    with output.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(columns)
        writer.writerows(rows)
