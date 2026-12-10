"""Log wheel odometry while commanding a short movement in Gazebo only."""
import csv
import time
import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry

rclpy.init()
node = rclpy.create_node("course_drive_measurement")
publisher = node.create_publisher(Twist, "/cmd_vel", 10)
readings = []

def record(message):
    stamp = message.header.stamp
    readings.append((stamp.sec + stamp.nanosec/1e9, message.pose.pose.position.x))

node.create_subscription(Odometry, "/odom", record, 10)
try:
    deadline = time.monotonic() + 20
    while not readings or not publisher.get_subscription_count():
        if time.monotonic() >= deadline:
            raise RuntimeError("Start the course world and both bridge endpoints first.")
        rclpy.spin_once(node, timeout_sec=0.1)
    start, origin = readings[-1]
    command = Twist()
    deadline = time.monotonic() + 20
    while readings[-1][0] - start < 3:
        if time.monotonic() >= deadline:
            raise RuntimeError("Simulation clock stopped advancing.")
        command.linear.x = 0.2 if readings[-1][0] - start < 2 else 0.0
        publisher.publish(command)
        rclpy.spin_once(node, timeout_sec=0.05)
    with open("live-drive.csv", "w", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["sim_time_s", "wheel_x_m"])
        writer.writerows((t-start, x-origin) for t,x in readings if t >= start)
    print(f"wheel displacement: {readings[-1][1]-origin:.3f} m (ideal: 0.400 m)")
finally:
    publisher.publish(Twist())
    node.destroy_node()
    rclpy.shutdown()
