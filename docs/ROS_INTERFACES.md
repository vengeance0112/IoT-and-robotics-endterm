# ROS interfaces and inspection commands

Run the demo first and source `env.sh` from the project root in a second terminal. ROS topics carry streams. Services answer a request. Actions handle longer operations such as navigation and report whether a goal succeeded, failed or was cancelled.

| Interface | Role | How it is used |
| --- | --- | --- |
| `/clock` | Gazebo simulation time | Keeps timestamped messages and transforms in the same time source |
| `/scan` | Laser scan | AMCL localization and Nav2 obstacle data |
| `/rgbd/image`, `/rgbd/depth_image`, `/rgbd/camera_info` | Color, depth and intrinsics | Identifies the cube and converts a pixel into a point |
| `/imu` | Inertial sensor stream | Available for inspection independently of the localization path |
| `/tf`, `/tf_static` | Frame transforms | Relates map, odom, base and sensor frames |
| `/joint_states` | Joint measurements | Supplies positions to robot state publisher and supports controller inspection |
| `/drive/cmd_vel` | Stamped base velocity | Nav2 drives the route. The mission uses this interface for local alignment and clearing the delivery stand. |
| `/navigate_to_pose` | Nav2 action | Executes pickup, delivery and home goals |
| `/move_action` | MoveIt action | Plans and executes arm goals through the arm controller |
| `/arm_controller/follow_joint_trajectory` | Arm action | Receives the timed four-joint path |
| `/hand_controller/follow_joint_trajectory` | Gripper action | Receives positions for both prismatic joints |
| `/cube_pose` | Simulated cube pose | Confirms the physical lift and final release location |
| `/mission/status` and `/cube_marker` | Mission text and detected target visualization | Help identify the current stage and camera target |

## Inspect a running mission

```bash
source env.sh
ros2 control list_controllers
ros2 lifecycle get /bt_navigator
ros2 action list -t
ros2 topic echo /joint_states --once
ros2 topic echo /rgbd/camera_info --once
ros2 topic echo /cube_pose --once
ros2 run tf2_ros tf2_echo map base_link
```

Run `ros2 topic echo /mission/status` to follow the mission and use Ctrl+C to stop the subscriber. If an interface is missing, check [bridge.yaml](../src/mobile_manipulator_demo/config/bridge.yaml) for sensor mappings, [controllers.yaml](../src/mobile_manipulator_demo/config/controllers.yaml) for command interfaces, and the launch terminal for the node that owns the interface. Use [Verification and debugging](VERIFICATION_AND_DEBUGGING.md) to decide which layer to check next.
