# Simulation test report

See the [current obstacle detour results](OBSTACLE_VERIFICATION.md) for the revised room. The integration trials below document the earlier layout.

Environment: Ubuntu 24.04 under WSL 2, ROS 2 Jazzy, Gazebo Harmonic 8.15.0. The runnable subsystem checks are in `check_demo.sh` and the captured output is in `evidence/subsystems.txt`.

| Check | Observed result | Evidence |
| --- | --- | --- |
| Expand and validate URDF | Pass. Robot tree parsed, including four drive wheels, four arm joints and two fingers. | evidence/subsystems.txt |
| Gazebo world and spawn | Pass. Robot spawned in the room and camera, scan and physics systems ran. | Trial 09 summary below |
| Drive, arm, fingers and joint feedback | Pass. Four controller groups active. Drive reached the pickup and arm and finger actions executed. | evidence/subsystems.txt, Trial 09 summary below |
| Simulated sensors | Pass. Received LiDAR, RGB, depth, camera calibration, IMU and clock messages. | evidence/subsystems.txt |
| Nav2 and localization | Pass for pickup. AMCL, map server, planner, controller and navigator reached active state. | Trial 09 summary below |
| RGB-D detection | Pass. Trial 09 estimated a target of (0.429, -0.026, 0.148) m in the base frame. | Trial 09 summary below |
| MoveIt execution | Pass. Planned and executed approach, lift and carry motions. | Trial 09 summary below |
| Physical grasp | Pass on observed runs. The cube center rose from about 0.140 m to 0.237 m in trial 05 and 0.236 m in trial 09. | Trial 05 and 09 summaries below, evidence/before-obstacle-move/gazebo-pickup.png |
| Graphical tools | Gazebo and RViz opened over WSLg. | evidence/before-obstacle-move/gazebo-pickup.png, evidence/before-obstacle-move/rviz.png |
| MATLAB visual walkthrough | Passed on Windows in MATLAB R2026b Update 3. All three forward-kinematics checks passed at a tolerance of 1e-8 m. The figure exported. | evidence/matlab-test.log, evidence/matlab-arm-poses.png |

## Integration trials

| Trial | Outcome |
| --- | --- |
| 03 | Reached pickup and detected the cube. MoveIt rejected time parameterization because acceleration limits were missing. |
| 04 | Startup stalled during Nav2 lifecycle configuration. Local discovery and UDP-only middleware configuration improved subsequent startup. |
| 05 | Physically lifted the cube. Nav2 stopped progressing when turning near the pickup platform. |
| 06 | Nav2 aborted the initial run after transform data briefly stopped. |
| 07 | Reached pickup but the first grasp slipped during lift. |
| 08 | Retried the grasp, lifted the cube and carried it. Nav2 reported a collision ahead just before the delivery-aisle waypoint. |
| 09 | Lifted and carried the cube. Nav2 timed out while waiting for path acknowledgment near the aisle waypoint. |
| 10 | The detected cube was outside the arm workspace at 51.7 cm. Added a camera-guided final approach. |
| 11 | Camera correction and lift succeeded. I stopped the trial when wheel slip caused a heading mismatch near the aisle. |

The simulation uses a prepared map and a known cube type. Planning uses robot collision geometry. Platforms are modeled in Gazebo and the navigation map. The MoveIt collision scene does not use a live 3D occupancy map.

The contact grasp uses the simulated finger geometry and friction. Cube-pose readings are checks only. The simulation never sets the cube's position during the mission.

## Trial 12 passed end to end

The final run used Gazebo odometry as motion input to AMCL. The mission took approximately 197 seconds from initialization to completion with the simulation server running headlessly. Two missed grasps triggered automatic retries. The third lift reached 0.244 m. The cube rested at (0.5275, 0.6875, 0.1400) m on the green stand, about 3.3 cm from its horizontal center. Nav2 returned success at home. AMCL reported 0.006 m error. Gazebo measured the stopped base at (-1.5323, -0.6791) m versus (-1.45, -0.68) m, giving 8.2 cm actual position error. Only one complete pass has been observed with this configuration.

See evidence/mission.txt, evidence/home.txt, evidence/delivery-pose.txt and logs/trial-12.log.

## Current diagonal route with Gazebo and RViz

The first startup failed during planner activation. The next launch completed in 174 seconds. Nav2 accepted exactly three goals, pickup, direct delivery and home. The third grasp lifted the cube to 0.236 m. It settled 8.2 cm from the green stand center. Gazebo measured 5.6 cm home error and AMCL estimated 6.8 cm. The map marks both platforms occupied and the X free. See evidence/direct-mission.txt, direct-cube.txt and direct-home.txt. Earlier trials used the original layout.

See [Grasp verification](GRASP_VERIFICATION.md) for the final gripper and three repeatability trials.

## Evidence and version history

Earlier launch and grasp experiments explain why the current controller waits for localization, verifies the physical lift and keeps bounded retries. The final recorded repeatability series is in [Grasp verification](GRASP_VERIFICATION.md). The trace files keep the original ROS package name because they were captured before the package rename.

See the [verification and debugging guide](VERIFICATION_AND_DEBUGGING.md) for the tools, decisions and follow-up checks.
