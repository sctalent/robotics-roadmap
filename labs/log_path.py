#!/usr/bin/env python3
"""Log where odometry thinks the robot is and where the map says it is, for measure.py path.

  python3 log_path.py path.csv --ros-args -p use_sim_time:=true        stop with Ctrl-C after the drive
  python3 measure.py path path.csv

Columns: x, y as odometry sees them, and true_x, true_y as the map sees them. Both start at the same point, so the
difference is the drift since this program was started. "True" here means corrected by SLAM or AMCL: good enough to
see drift, but not an independent measurement.
"""
import argparse
import csv
import math

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.time import Time
from rclpy.utilities import remove_ros_args
from tf2_ros import Buffer, TransformException, TransformListener


class PathLogger(Node):
    def __init__(self, options, writer):
        super().__init__("log_path")
        self.options, self.writer, self.count = options, writer, 0
        self.start = None                                    # where the odom frame lies on the map when we begin
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.create_timer(0.1, self.tick)

    def pose(self, frame, child):
        t = self.buffer.lookup_transform(frame, child, Time()).transform
        return t.translation.x, t.translation.y, 2 * math.atan2(t.rotation.z, t.rotation.w)

    def tick(self):
        o = self.options
        try:
            x, y, _ = self.pose(o.estimate, o.body)
            mx, my, _ = self.pose(o.reference, o.body)
            self.start = self.start or self.pose(o.reference, o.estimate)
            sx, sy, turn = self.start
            dx, dy, c, s = mx - sx, my - sy, math.cos(turn), math.sin(turn)
            true = (c * dx + s * dy, c * dy - s * dx)            # the map position, seen from where odom was at the start
            self.writer.writerow([f"{v:.4f}" for v in (x, y, *true)])
            self.count += 1
        except TransformException as problem:
            self.get_logger().warning(f"waiting: {problem}", throttle_duration_sec=2.0)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file")
    parser.add_argument("--estimate", default="odom")
    parser.add_argument("--reference", default="map")
    parser.add_argument("--body", default="base_link")
    options = parser.parse_args(remove_ros_args()[1:])
    rclpy.init()
    with open(options.file, "w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["x", "y", "true_x", "true_y"])
        node = PathLogger(options, writer)
        try:
            rclpy.spin(node)
        except (KeyboardInterrupt, ExternalShutdownException):
            pass
        except Exception:
            if rclpy.ok():                                      # an error while Ctrl-C shuts ROS down is harmless
                raise
        print(f"{node.count} positions written to {options.file}")


if __name__ == "__main__":
    main()
