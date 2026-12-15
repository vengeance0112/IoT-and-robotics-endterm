# Verification, debugging and feedback

The project was tested in Ubuntu 24.04 under WSL 2 with ROS 2 Jazzy and Gazebo Harmonic. The checks covered model parsing, launch readiness, message flow, controlled movement and physical delivery. The [test report](TEST_REPORT.md) records earlier attempts. The [repeatability report](GRASP_VERIFICATION.md) describes the three consecutive final grasp trials and links their logs.

## How we checked each layer

| Layer | Tools and evidence | What counted as success |
| --- | --- | --- |
| Robot model | Xacro and `check_urdf`, invoked by `check_demo.sh` | The description expands, the joint tree parses, and wheel, arm, finger and sensor links connect to the base. |
| Simulator and controllers | Gazebo, launch logs and `ros2 control list_controllers` | Robot spawns and the drive, arm, hand and state broadcaster all activate. |
| Clock and sensors | `ros2 topic echo` and RViz | Simulation time advances. Scan, RGB, depth, calibration, IMU, odometry and joint states arrive. |
| Localization | TF, map visualization and Nav2 lifecycle status | The navigator becomes active and the robot pose can be expressed in the map frame. |
| Perception | Mission camera estimate and RViz target marker | Color and depth locate the red cube and produce a point in the base frame. |
| Navigation | Nav2 action results and goal lines in the logs | The robot reaches pickup, makes one direct delivery trip and completes the home goal. |
| Manipulation | MoveIt action results, finger controller and Gazebo cube poses | The arm moves, the gripper closes, the cube rises, and the cube settles on green after release. |
| MATLAB geometry | Forward-kinematics checks and exported figure | The Ready, Grip and Lift calculations reconstruct the corresponding tool targets. |

The captured subsystem output is in [subsystems.txt](../evidence/subsystems.txt). MATLAB was tested separately and its [log](../evidence/matlab-test.log) records the three pose checks.

## Problems observed and what changed

| Observation | How it was narrowed down | Change and follow-up |
| --- | --- | --- |
| MoveIt failed while timing an early arm path | The test report records a missing joint acceleration limit in the time-parameterization step | Added explicit acceleration limits for the arm joints in the autonomy launch. Subsequent logs record executed arm trajectories. |
| Nav2 occasionally stalled or failed during activation | Lifecycle error lines and TF timestamps distinguished startup issues from gripper issues. Earlier reruns also revealed Gazebo servers from previous launches still publishing simulation time. | Cleaned up old project servers and isolated the repeatability launches by ROS domain and Gazebo partition. Confirmed active Nav2 nodes before sending a goal. |
| The earlier route went via an aisle waypoint | Mission goal logs showed an additional navigation goal. The demo feedback asked for a direct pickup-to-drop-off transfer and clearer station separation. | Separated the stands, added the visible X, and used one delivery goal from pickup. Logs show three successful mission goals overall. |
| The arm target was sometimes out of reach | Camera estimates were inspected in the base frame. An earlier run reported a forward distance of 51.7 cm. | Added camera-guided base alignment before lowering the gripper. The controller checks fresh RGB-D frames and stops the base before moving the arm. |
| The first lift could fail even with a centered cube | The finger and arm commands could finish while the cube remained on the stand. The cube-pose check identified the missed lift. | Tuned finger contact length and closure, changed the final approach to descend from above, allowed contact to settle, and slowed the lift. Retained automatic realignment and retries. The final three runs all lifted on attempt one. |
| Reported home error differed from the simulation position error | Compared the localization result in the mission log with the final Gazebo pose | The repeatability table uses Gazebo ground-truth positions for drop-off and return, with localization error kept as a separate diagnostic. |

Earlier tuning outcomes are summarized in the [test report](TEST_REPORT.md). [Trial 12](../logs/trial-12.log) and [the route test](../logs/direct2.log) preserve logs from earlier configurations. The final [three-run evidence](GRASP_VERIFICATION.md) supports the reported first-attempt results. The logs cover the fixed scene and payload used in those tests.

## How to reproduce the checks

1. Start a fresh world from the repo root with `./run_demo.sh gui:=false`. Record the terminal output. If inspecting components manually, add `mission:=false`.
2. Open a second terminal and run `./check_demo.sh` from the repo root. Check activation, sensor delivery and action availability before interpreting motion errors.
3. Read the log in order. Check startup, pickup navigation, detection, grasp attempt, physical lift, direct delivery, physical placement and return. A successful arm trajectory cannot establish that the payload moved.
4. For the final errors, compare simulated cube X/Y against (−1.85, 1.22) and simulated robot X/Y against (−1.45, −1.22). Calculate the horizontal distance from the coordinate differences. For time, subtract the initial mission log timestamp from the completion timestamp.
5. Stop the launch before starting another trial. Let each new run start with the cube on yellow and the robot over X. Keep failed logs so changes can be evaluated against observed behavior.
