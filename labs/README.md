# Robotics engineering lab kit

Extract the complete archive. From the extracted folder run the numbered Python file shown in your learning path stage with Python 3.8 or later. Each numbered program runs independently using the Python standard library. Run it again with `--fault` to investigate a changed assumption. Scripts producing traces write a named CSV in the current folder. Save a copy before comparing runs. The input files stay in the data folder. Published reference results are in reference.txt.

The mobile-base experiments share the same topics, frame conventions and trace formats. Teaching models state their own wheel scale, load and slip assumptions. The two-link arm uses 0.30 m links for the workspace exercise. The single-joint experiments isolate gravity or inertia under their stated loads. See data/README.txt for recording sources, units and licenses.

## Tools for your own measurements

The practice guides on the learning path use these files.

- `measure.py` turns a CSV file into numbers: offset and spread, message rate and age, step response, trajectory error, success rate with its interval. Standard library only. Run `python3 measure.py demo` to write example files, and `python3 measure.py` to see all commands.
- `log_topic.py` writes chosen fields of any ROS 2 topic to a CSV file for `measure.py`. Needs a sourced ROS 2 Lyrical terminal.
- `log_path.py` logs the robot's position from odometry next to the corrected one from the map, so that `measure.py path` can report the drift.
- `replay_tf.py` lets you use a bag again that was recorded during SLAM: it leaves out the old `map -> odom` correction and can make the odometry wrong on purpose (`--scale 1.03`).
- `nav_trials.py` drives the same Nav2 course several times and records result, time, recoveries and closest distance. Needs a running Nav2 and `ros-lyrical-nav2-simple-commander`. Use it in simulation first. On a real robot keep a person next to the stop button.
- `base.urdf` is a small two-wheeled robot with a LiDAR for RViz and `check_urdf`.

## Run the ROS 2 and Gazebo integration

Use ROS 2 Lyrical, Gazebo Jetty and ros_gz_bridge in a sourced ROS environment. Use the same ROS domain in three terminals, isolated from other robots. Run commands from the extracted kit. This exercise commands only the included simulated world.

1. In terminal one run `gz sim -s -r base.sdf`.
2. In terminal two run `ros2 run ros_gz_bridge parameter_bridge '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist' '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry'`.
3. In terminal three run `ros2 topic info /cmd_vel -v` and `python3 live_drive.py`. Expect forward wheel travel near 0.40 m and a stationary tail in live-drive.csv. The supplied reference capture is in data/live-drive.csv. Simulation scheduling affects the last few millimetres. Stop the world and bridge with Ctrl-C.

To repeat with Docker on Linux, open a shell using `docker run --rm -it -v "$PWD:/kit" -w /kit --name robotics-course osrf/ros:lyrical-desktop-full bash`. For the other terminals use `docker exec -it robotics-course bash` and source `/opt/ros/lyrical/setup.bash` in each shell. Files created in a bind mount may be owned by the container user.

## CAD and C++

Open bracket.scad in OpenSCAD, render with F6 and measure the nominal pitch of 30 mm. For an STL export run `openscad -o bracket.stl bracket.scad`. Inspect the centered-hole fit with 07_fit.py. To cross-check the wheel conversion run `c++ -std=c++17 encoder.cpp -o encoder && ./encoder`.
