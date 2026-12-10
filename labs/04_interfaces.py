"""Audit the endpoint contracts required by the live bridge exercise."""
from common import FAULT

publisher = ("/cmd_vel", "geometry_msgs/msg/Twist", "reliable")
subscriber = ("/cmd_vel", "geometry_msgs/msg/Twist", "reliable")
if FAULT:
    subscriber = ("/cmd_vel", "geometry_msgs/msg/TwistStamped", "reliable")
for key, offered, requested in zip(("topic", "type", "reliability"), publisher, subscriber):
    print(key, offered, requested)
# Reliability compatibility is asymmetric: reliable writers serve best-effort readers too.
matches = publisher[:2] == subscriber[:2] and (
    publisher[2] == "reliable" or subscriber[2] == "best_effort")
print("compatible:", matches)
