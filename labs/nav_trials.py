#!/usr/bin/env python3
"""Drive the same Nav2 course several times and write one CSV row per goal. Needs a running Nav2.

  python3 nav_trials.py --runs 10 --goals "1.0,0.5,0" "-0.5,0.5,90"     goals are x,y,heading in metres and degrees
  python3 nav_trials.py --runs 10 --goals ... --out after.csv --ros-args -p use_sim_time:=true

Columns: run, goal, result, seconds, recoveries, closest_m.
result     ok, failed, canceled, timeout, or rejected (Nav2 did not accept the goal)
closest_m  smallest LiDAR range on the way. It is measured from the LiDAR, not from the edge of the robot:
           subtract the distance from the LiDAR to the edge in that direction to get the free space.
"""
import argparse
import csv
import math
import re

import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from rclpy.qos import qos_profile_sensor_data
from rclpy.utilities import remove_ros_args
from sensor_msgs.msg import LaserScan


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--goals", nargs="+", required=True)
    parser.add_argument("--runs", type=int, default=10)
    parser.add_argument("--timeout", type=float, default=120.0, help="seconds before a goal counts as failed")
    parser.add_argument("--scan", default="/scan")
    parser.add_argument("--out", default="trials.csv")
    # A goal such as -1.0,0.5,0 looks like an option to argparse. A space in front tells it that it is a value.
    options = parser.parse_args([" " + a if re.match(r"-[\d.]", a) else a for a in remove_ros_args()[1:]])
    goals = [tuple(float(v) for v in g.split(",")) for g in options.goals]

    rclpy.init()
    nav, closest = BasicNavigator(), [math.inf]

    def now():
        return nav.get_clock().now().nanoseconds / 1e9

    def on_scan(scan):
        seen = [r for r in scan.ranges if scan.range_min < r < scan.range_max]
        closest[0] = min([closest[0], *seen])

    nav.create_subscription(LaserScan, options.scan, on_scan, qos_profile_sensor_data)
    while now() == 0:                                   # simulated time is 0 until the first /clock message arrives
        rclpy.spin_once(nav, timeout_sec=0.1)
    good = total = 0
    with open(options.out, "w", newline="") as stream:
        out = csv.writer(stream)
        out.writerow(["run", "goal", "result", "seconds", "recoveries", "closest_m"])
        for run in range(1, options.runs + 1):
            for number, (x, y, heading) in enumerate(goals, 1):
                pose = PoseStamped()
                pose.header.frame_id, pose.header.stamp = "map", nav.get_clock().now().to_msg()
                pose.pose.position.x, pose.pose.position.y = x, y
                pose.pose.orientation.z = math.sin(math.radians(heading) / 2)
                pose.pose.orientation.w = math.cos(math.radians(heading) / 2)
                closest[0], recoveries, begin, late = math.inf, 0, now(), False
                if not nav.goToPose(pose):
                    result = "rejected"                 # without this check the previous goal's result would be read again
                else:
                    while not nav.isTaskComplete():
                        feedback = nav.getFeedback()
                        if feedback:
                            recoveries = feedback.number_of_recoveries
                        if not late and now() - begin > options.timeout:
                            late = True
                            nav.cancelTask()
                    result = "timeout" if late else {TaskResult.SUCCEEDED: "ok", TaskResult.CANCELED: "canceled"}.get(nav.getResult(), "failed")
                total, good = total + 1, good + (result == "ok")
                out.writerow([run, number, result, f"{now() - begin:.1f}", recoveries, f"{closest[0]:.2f}"])
                stream.flush()
    print(f"{good} of {total} goals reached, written to {options.out}")
    print(f"next: python3 measure.py success {good} {total}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
