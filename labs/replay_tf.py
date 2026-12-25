#!/usr/bin/env python3
"""Use a bag again that was recorded while SLAM was running, and damage its odometry on purpose.

/tf in such a bag also holds the old correction, map -> odom. A new SLAM publishes its own, and the two would fight.
This node passes on everything except the old correction. --scale 1.03 makes every distance 3% too long, as if the
wheel radius in the settings were 3% too large (headings stay as recorded). Stop the simulator first, then:

  ros2 launch slam_toolbox online_async_launch.py use_sim_time:=true
  python3 replay_tf.py --scale 1.03 --ros-args -p use_sim_time:=true
  ros2 bag play loop1 --remap /tf:=/tf_bag /odom:=/odom_bag

The bag must contain /clock. If it does not, let the player make one: add --clock 100.
"""
import argparse

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.utilities import remove_ros_args
from tf2_msgs.msg import TFMessage


class Replay(Node):
    def __init__(self, options):
        super().__init__("replay_tf")
        self.options = options
        self.out = self.create_publisher(TFMessage, "/tf", 100)
        self.create_subscription(TFMessage, "/tf_bag", self.pass_on, 100)

    def pass_on(self, message):
        keep = [t for t in message.transforms if t.header.frame_id.lstrip("/") != self.options.map]
        for t in keep:
            if t.header.frame_id.lstrip("/") == self.options.odom:
                t.transform.translation.x *= self.options.scale
                t.transform.translation.y *= self.options.scale
        if keep:
            self.out.publish(TFMessage(transforms=keep))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--scale", type=float, default=1.0)
    parser.add_argument("--odom", default="odom")
    parser.add_argument("--map", default="map")
    options = parser.parse_args(remove_ros_args()[1:])
    rclpy.init()
    try:
        rclpy.spin(Replay(options))
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except Exception:
        if rclpy.ok():                                      # an error while Ctrl-C shuts ROS down is harmless
            raise


if __name__ == "__main__":
    main()
