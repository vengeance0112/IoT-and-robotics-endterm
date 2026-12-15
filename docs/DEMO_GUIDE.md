# Presentation and live demo

1. Start with the goal in one sentence. The robot moves one cube between two stands and returns home.
2. From the workspace run `./run_demo.sh`. Add `rviz:=true` for the map and scan.
3. In Gazebo, point out the four wheels, upright, arm and fingers. The blue X marks home. The robot drives to yellow, then directly across the room to green. The stands are 4.43 m apart.
4. Follow the terminal through navigation, camera detection, arm movement and the cube-height checks. State the observed result after the sequence finishes.
5. For one subsystem at a time, run `./run_demo.sh mission:=false`. Source `env.sh` in a second terminal. Run `ros2 run mobile_manipulator_demo mission --ros-args -p use_sim_time:=true -p stage:=vision` for navigation plus detection. Change `vision` to `pickup` to also try the lift. Restart the simulator before each attempt.

Nav2 moves the base. The camera locates the cube. MoveIt plans the arm path and ros2_control executes it. The mission checks action results and actual cube movement.
Use the [station image](images/stations.png) and [final timing table](GRASP_VERIFICATION.md) to explain the three recorded runs.

## MATLAB walkthrough

Run arm_walkthrough from the matlab directory. Point to Ready, Grip and Lift. The red dot is the target, and the blue segments show the arm geometry. Inverse kinematics calculates the angles. Forward kinematics checks that those angles place the tool tip at the target in the model. The [exported MATLAB figure](../evidence/matlab-arm-poses.png) records the verified poses.

## What to observe

| Stage | Gazebo | RViz or terminal |
| --- | --- | --- |
| Start | Robot rests on the blue X | Localization becomes active on the room map |
| Pickup | Robot approaches the yellow stand and centers itself | RGB-D estimate and grasp attempt number appear |
| Lift | Cube rises with the closed fingers | Independent cube-height check confirms pickup |
| Delivery | Robot crosses the room and releases on green | One direct delivery goal, then placement verification |
| Finish | Robot retracts the arm and returns to the X | Mission completion and estimated home error |

The three reference runs took 2:33 to 2:43. If a live run differs, report the observed result and use the saved logs to compare stages.
