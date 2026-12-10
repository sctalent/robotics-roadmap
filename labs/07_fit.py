"""Check the pitch and clearance of the supplied parametric CAD plate."""
from common import FAULT
from pathlib import Path
import re

source = Path(__file__).with_name("bracket.scad").read_text()
dims = {name: float(value) for name, value in re.findall(r"^(\w+) = ([\d.]+);", source, re.M)}
mating_pitch = 31 if FAULT else 30
error = abs(dims["pitch"] - mating_pitch) / 2
clearance = (dims["hole_d"] - 3.0) / 2
print(f"per-hole offset: {error:.2f} mm, radial clearance: {clearance:.2f} mm")
print("nominal centred fit:", error <= clearance)
