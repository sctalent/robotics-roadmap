#!/usr/bin/env python3
"""Write chosen fields of any ROS 2 topic to a CSV file for measure.py. Needs a sourced ROS 2 terminal.

  python3 log_topic.py /scan scan.csv --seconds 30
  python3 log_topic.py /odom odom.csv pose.pose.position.x pose.pose.position.y --seconds 60
  python3 log_topic.py /imu imu.csv angular_velocity.z linear_acceleration.z

Every row starts with stamp (from the message header) and received (this computer's clock), in seconds.
For simulated time add:  --ros-args -p use_sim_time:=true
"""
import argparse
import csv
import re
import struct

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.utilities import remove_ros_args
from ros2topic.api import get_msg_class


def pick(message, field):
    """Follow a path such as pose.pose.position.x or ranges[0]."""
    for name, index in re.findall(r"([A-Za-z_]\w*)|\[(\d+)\]", field):
        message = getattr(message, name) if name else message[int(index)]
    return message


class Logger(Node):
    def __init__(self, options, writer):
        super().__init__("log_topic")
        kind = get_msg_class(self, options.topic, blocking=True)
        self.options, self.writer, self.count, self.begin = options, writer, 0, None
        names = list(kind.get_fields_and_field_types())
        # Only stamps wanted: read them from the raw bytes. Unpacking whole images in Python would lose frames.
        self.raw = not options.fields and names[0] == "header"
        self.has_header = "header" in names
        self.create_subscription(kind, options.topic, self.write, qos_profile_sensor_data, raw=self.raw)  # best effort hears everybody

    def write(self, message):
        now = self.get_clock().now().nanoseconds / 1e9
        if self.raw:                                            # 4 bytes of encoding, then seconds and nanoseconds
            sec, nanosec = struct.unpack_from("<iI" if message[1] & 1 else ">iI", message, 4)
            stamp = sec + nanosec / 1e9
        else:
            stamp = message.header.stamp.sec + message.header.stamp.nanosec / 1e9 if self.has_header else now
        self.begin = now if self.begin is None else self.begin
        if self.options.seconds and now - self.begin > self.options.seconds:
            raise SystemExit
        self.writer.writerow([f"{stamp:.6f}", f"{now:.6f}"] + [pick(message, f) for f in self.options.fields])
        self.count += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("topic")
    parser.add_argument("file")
    parser.add_argument("fields", nargs="*")
    parser.add_argument("--seconds", type=float, default=0, help="stop after this long (default: until Ctrl-C)")
    options = parser.parse_args(remove_ros_args()[1:])
    rclpy.init()
    with open(options.file, "w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["stamp", "received", *options.fields])
        node = Logger(options, writer)
        try:
            rclpy.spin(node)
        except (KeyboardInterrupt, ExternalShutdownException, SystemExit):
            pass
        except Exception:
            if rclpy.ok():                                      # an error while Ctrl-C shuts ROS down is harmless
                raise
        print(f"{node.count} messages written to {options.file}")


if __name__ == "__main__":
    main()
