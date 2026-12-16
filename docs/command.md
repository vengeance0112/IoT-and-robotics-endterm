# Linux and ROS 2 command reference

Run these commands in the **VS Code terminal connected to WSL: Ubuntu**. Use one terminal for the launch and a second for inspection. Keep the launch terminal open so it shows mission progress and errors.

## Start, check and reset

**Launch terminal**

```bash
cd ~/IoT/IoT-and-robotics-endterm
pwd
./run_demo.sh rviz:=true
```

**Inspection terminal**

```bash
cd ~/IoT/IoT-and-robotics-endterm
source env.sh
./check_demo.sh
```

The check script parses the robot description, checks controller activation, reads sensor samples and checks Nav2 and action availability. Wait for startup before running it. Source `env.sh` in each new inspection terminal so it uses the same ROS domain and Gazebo partition.

| Command | Use |
| --- | --- |
| `./build.sh` | Build after changing the model, launch files or Python source |
| `./run_demo.sh rviz:=true` | Start the full mission with Gazebo and RViz |
| `./run_demo.sh gui:=false` | Run the mission with Gazebo physics and terminal output |
| `./run_demo.sh mission:=false rviz:=true` | Inspect the system with automatic mission execution disabled |
| `./check_demo.sh` | Check the running system from a second terminal |

To reset, press **Ctrl+C** in the launch terminal, wait for the Bash prompt, and launch again. The new Gazebo world starts with the robot at the X and the cube at pickup. Closing a viewer window alone can leave the launch running. Avoid starting a second copy while the first is active.

## Discover what is running

```bash
ros2 node list
ros2 topic list -t
ros2 service list -t
ros2 action list -t
ros2 param list
ros2 pkg executables mobile_manipulator_demo
ros2 launch mobile_manipulator_demo demo.launch.py --show-args
```

Use `ros2 node info /bt_navigator` to see the navigator's connections. Use `ros2 topic info /scan -v` or `ros2 topic info /rgbd/depth_image -v` to see publishers, subscribers and QoS settings. A topic can appear on the list before useful samples arrive.

## Inspect sensors and state

| Read one sample | What it tells you |
| --- | --- |
| `ros2 topic echo /clock --once` | Gazebo simulation time |
| `ros2 topic echo /scan --once --field header` | LiDAR timestamp and frame |
| `ros2 topic echo /rgbd/image --once --field header` | Color image timestamp and frame |
| `ros2 topic echo /rgbd/depth_image --once --field header` | Depth image timestamp and frame |
| `ros2 topic echo /rgbd/camera_info --once --field k` | Camera intrinsic calibration matrix |
| `ros2 topic echo /imu --once --field angular_velocity` | IMU angular velocity |
| `ros2 topic echo /drive/odom --once --field pose` | Wheel controller's odometry estimate |
| `ros2 topic echo /joint_states --once` | Measured joint names, positions and velocities |
| `ros2 topic echo /cube_pose --once` | Simulated cube position used to verify grasp and delivery |
| `ros2 topic echo /amcl_pose --once` | AMCL localization estimate, once localization publishes |

Use a header when you only need to check whether image messages arrive. It keeps the terminal from dumping the entire pixel array. `timeout 8s ros2 topic echo /scan --once --field header` limits the wait for a missing message. An exit code of 124 means the timeout expired.

```bash
ros2 topic hz /scan
ros2 topic hz /rgbd/image
ros2 topic hz /imu
```

Use **Ctrl+C** to stop each continuous command. Approximate configured rates are 10 Hz for LiDAR, 8 Hz for RGB-D and 25 Hz for IMU in simulation time. Reported wall-clock rates can be lower when Gazebo runs slower than real time.

<details>
<summary><strong>Check whether a missing message is reaching Gazebo</strong></summary>

```bash
gz topic -l
gz service -l
timeout 5s gz topic -e -t /scan -n 1
timeout 5s gz topic -e -t /model/red_cube/pose -n 1
ros2 topic info /cube_pose -v
```

If Gazebo has data and ROS has none, check the bridge logs and [bridge.yaml](../src/mobile_manipulator_demo/config/bridge.yaml). If both sides lack data, check whether the world started, the robot spawned, and simulation time advances.

</details>

## Inspect controllers, navigation and transforms

```bash
ros2 control list_controllers
ros2 control list_hardware_interfaces
ros2 lifecycle get /map_server
ros2 lifecycle get /amcl
ros2 lifecycle get /planner_server
ros2 lifecycle get /controller_server
ros2 lifecycle get /bt_navigator
ros2 action info /navigate_to_pose
ros2 action info /move_action
ros2 action info /arm_controller/follow_joint_trajectory
ros2 action info /hand_controller/follow_joint_trajectory
```

Expect the `drive`, `arm_controller`, `hand_controller` and `joint_state_broadcaster` controllers to be active. The action commands show whether the corresponding servers are available. An arm action returning success confirms motion. The separate cube pose confirms whether the payload actually lifted.

Run each transform command individually and stop it with **Ctrl+C** after reading a sample.

```bash
ros2 run tf2_ros tf2_echo map odom
ros2 run tf2_ros tf2_echo odom base_link
ros2 run tf2_ros tf2_echo base_link camera_optical
ros2 run tf2_ros tf2_echo map base_link
```

If `map → base_link` is missing, inspect the first two transforms. The demo uses AMCL for `map → odom` and the Gazebo odometry bridge for `odom → base_link`. The wheel odometry topic is a separate estimate.

## Watch mission progress and capture logs

Start this from the inspection terminal before the stage you want to observe:

```bash
ros2 topic echo /mission/status
```

For a saved diagnostic run, start Gazebo from the launch terminal with:

```bash
set -o pipefail
mkdir -p local-logs
run_log="local-logs/demo-$(date +%Y%m%d-%H%M%S).log"
./run_demo.sh rviz:=true 2>&1 | tee "$run_log"
```

Then use the matching file from the inspection terminal:

```bash
ls -lt local-logs
latest_log=$(ls -t local-logs/demo-*.log | head -n 1)
tail -n 50 "$latest_log"
grep -niE 'error|warn|failed|timeout|extrapolat' "$latest_log" | tail -n 40
grep -nE 'Navigate to pickup|Grasp attempt|Cube lift verified|drop-off|Delivery verified|MISSION COMPLETE|MISSION FAILED' "$latest_log"
```

Some startup warnings can be temporary. Read the lines before and after the error, then check the component's final state. The saved trial logs are under [evidence/repeatability](../evidence/repeatability), with interpretation in the [verification guide](VERIFICATION_AND_DEBUGGING.md).

## Check Linux processes and resources

| Command | Use |
| --- | --- |
| `pwd`, `ls -lah` | Verify the project directory and list files |
| `top` | See live CPU, RAM and process usage. Press `q` to exit. |
| `ps -eo pid,ppid,stat,%cpu,%mem,comm,args --sort=-%cpu \| head -n 15` | Find the busiest processes and their commands |
| `pgrep -af 'gz sim\|rviz2\|ros2 launch'` | Check for old simulator, viewer or launch processes |
| `free -h` | Check available memory and swap |
| `df -h .` | Check free space on the project's filesystem |
| `du -sh build install log local-logs 2>/dev/null` | Estimate generated folder sizes |
| `uname -a`, `cat /etc/os-release` | Identify the kernel and Linux distribution |
| `printenv ROS_DISTRO ROS_DOMAIN_ID GZ_PARTITION DISPLAY WAYLAND_DISPLAY` | Check the ROS environment and graphical session |
| `command -v ros2 gz colcon` | Check whether the shell can find the tools |
| `git status --short --untracked-files=normal` | See local file changes, including any new logs |

If CPU stays high and sensor messages arrive slowly, use `top` to identify which process is busy and compare against a run with `gui:=false`. If you find an old simulation, stop it from its own launch terminal where possible. Restarting the mission is enough to reset the world.

## Isolate a failure

1. **Launch and discovery.** Verify you are in the project, source `env.sh`, then check nodes and clock. Stop any older copy of this project's simulator before relaunching.
2. **Sensors and transforms.** Read one scan and both RGB-D headers. Check `map → odom → base_link` and `base_link → camera_optical`.
3. **Controllers and actions.** Confirm the four controllers are active and the Nav2, MoveIt and gripper action servers are listed.
4. **Pickup and delivery.** Follow the mission log and inspect `/cube_pose` after lifting and release. Compare a failure with the recorded successful stage in a trial log.

See the [interface map](ROS_INTERFACES.md), [demo guide](DEMO_GUIDE.md) and [calculations](calculations.md) for how to interpret the measurements.
