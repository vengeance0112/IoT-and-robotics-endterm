# Phase 2. Controllers and sensors

Start `./run_demo.sh mission:=false`. In another terminal in the workspace, source `env.sh` and run:

```bash
ros2 control list_controllers
ros2 topic echo /scan --once --field header
ros2 topic echo /rgbd/camera_info --once --field k
ros2 topic echo /imu --once --field header
ros2 topic echo /drive/odom --once --field pose
```

The clock and sensors travel from Gazebo to ROS through ros_gz_bridge. The Gazebo ros2_control plugin applies wheel and arm commands to simulated joints and reports their state. The drive controller coordinates two wheels on each side.

## Check the interfaces

The controller list should show `drive`, `arm_controller`, `hand_controller` and `joint_state_broadcaster` as active. The first controls the wheels, the second moves the four arm joints, the third opens and closes the fingers, and the broadcaster publishes joint positions. The bridge settings are in `config/bridge.yaml` and the controller settings are in `config/controllers.yaml`.

## Follow a signal

The bridge converts Gazebo messages to ROS message types. Sensor topics are streams; an action goal has a result and can be cancelled. Nav2 feeds the differential-drive controller. MoveIt sends a joint trajectory to the arm controller, and the mission sends a separate trajectory to close the fingers. When investigating missing data, start with simulation time, then sensor messages, TF and finally the action server. Motion checks depend on all of these.
