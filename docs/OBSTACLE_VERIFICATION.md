# Obstacle detour verification

The gray box sits directly between the blue X and the yellow pickup stand. Gazebo uses a static collision box and Nav2 uses the corresponding occupied cells in the room map. The box still measures 0.50 × 0.55 × 0.54 m. Its center is at (−0.150, −1.220, 0.270) m. The home and pickup base goals both have a Y coordinate of −1.220 m, so a straight line would cross the obstacle's footprint. The open aisle runs along the side closer to the room center.

## How the robot goes around it

The mission sends one goal to the pickup area. NavFn searches the global costmap for an open route. The costmaps use the fixed occupied cells and also take live LiDAR data from `/scan`. Nav2's path follower steers the base along the detour before the camera and arm take over. Pickup, delivery and return use the same goals and grasp retry logic as before.

![Gazebo during the obstacle detour](../evidence/obstacle-detour.png)

## What was measured

The plot compares the path published on `/plan` and the driven base positions read from `odom → base_link`. Gazebo odometry uses the same start coordinates as the room. Run 2's planned pickup path covered about 3.19 m compared with the 2.80 m straight line. Over the box's X span, the recorded base center stayed about 0.41 m or more outside its interior edge. This is a center-to-edge measurement. The closest distance from the body depends on the footprint and heading.

One scan contained up to **53 LiDAR endpoints** near the box when projected from the sensor into the room. The count uses a small tolerance around the box to account for scan and pose timing. The path and scan together show an avoided mapped obstacle and a live sensor return from that area. A suddenly introduced obstacle would be a separate test.

![Recorded plan and driven track](../evidence/obstacle-route.png)

## End-to-end results

Run 1 used Gazebo and RViz with their graphical interfaces. Runs 2 and 3 used fresh launches in isolated ROS domains and Gazebo partitions. A Gazebo viewer attached to Run 3 for the lift and carry captures. Each numbered run verified the physical cube lift and release and finished at X.

| Run | Successful pickup attempt | Lift height | Drop-off error | Return-to-X error | Total time |
| --- | ---: | ---: | ---: | ---: | ---: |
| [1](../evidence/obstacle-trials/run-1.log) | 1 | 23.8 cm | 8.3 cm | 6.1 cm | 2:46 |
| [2](../evidence/obstacle-trials/run-2.log) | 1 | 23.8 cm | 10.0 cm | 4.8 cm | 2:43 |
| [3](../evidence/obstacle-trials/run-3.log) | 1 | 23.9 cm | 9.0 cm | 5.5 cm | 2:39 |

Lift height is the cube center's height above the floor. Placement and return errors are horizontal distances calculated from the final Gazebo poses to the green stand center and the blue X. The final base pose is reported in Gazebo odometry. Total time is wall-clock time from the first mission log to completion.

| Run | Pickup arrival | Lift verified | Delivery arrival | Placement verified | Home |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 0:33 | 0:48 | 1:44 | 1:51 | 2:46 |
| 2 | 0:28 | 0:43 | 1:39 | 1:46 | 2:43 |
| 3 | 0:29 | 0:43 | 1:36 | 1:44 | 2:39 |

An additional overlapping diagnostic launch lost simulation clock updates during the grasp and timed out. The remaining verification runs were restarted individually. For a live demo, wait for the previous launch to close before starting another.

## Reproduce the check

1. In the WSL workspace, run `./build.sh` after changing the map or world.
2. Run `./run_demo.sh rviz:=true`.
3. In Gazebo, watch the base leave X and pass around the gray box before reaching yellow.
4. In another WSL terminal, source `env.sh`. Inspect the live laser ranges with `ros2 topic echo /scan --once --field ranges` and capture the global plan during the pickup drive with `ros2 topic echo /plan --once`.
5. Watch for `Cube lift verified`, `Delivery verified`, and `MISSION COMPLETE`. Press Ctrl+C in the launch terminal and let the processes stop before repeating.

[Raw mission logs, poses and route data](../evidence/obstacle-trials/) · [Lift capture](../evidence/obstacle-lift-full.png) · [Carry capture](../evidence/obstacle-carry.png) · [Final Gazebo view](../evidence/obstacle-delivery-return.png) · [Earlier grasp tuning](GRASP_VERIFICATION.md)
