"""A robot loses its cloud link; compare the robot's lease with the cloud's reassignment timeout."""
from common import FAULT, trace

CLOUD_TIMEOUT = 3          # s of silence before the cloud gives the job to another robot
LEASE = 5 if FAULT else 2  # s a robot keeps working after its last message from the cloud
OUTAGE = range(4, 10)      # seconds when robot B cannot reach the cloud

owner, last_seen, last_ack = "B", 0, 0
rows = []
for t in range(0, 15):
    link = t not in OUTAGE
    if link:
        last_seen = last_ack = t          # heartbeat reaches the cloud, and the ack comes back
    elif owner == "B" and t - last_seen > CLOUD_TIMEOUT:
        owner = "A"                       # the cloud reassigns the job
    b_works = owner == "B" and t - last_ack <= LEASE
    if not link and owner == "A":
        b_works = t - last_ack <= LEASE   # B cannot know it was replaced until the link returns
    a_works = owner == "A"
    rows.append((t, int(link), owner, int(b_works), int(a_works)))
trace(["t_s", "link_up", "cloud_owner", "b_working", "a_working"], rows)
duplicate = sum(1 for r in rows if r[3] and r[4])
uncovered = sum(1 for r in rows if not r[3] and not r[4])
print(f"duplicate-work seconds: {duplicate}; uncovered seconds: {uncovered}")
