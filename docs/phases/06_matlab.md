# Phase 6. MATLAB walkthrough

Open the workspace's `matlab` directory in MATLAB and run `arm_walkthrough`. The three plots visualize the same link lengths and level-palm geometry used by the robot mission. Each pose is checked by applying forward kinematics to the recovered joint angles.

The exam simulation runs in Gazebo with ROS 2, Nav2 and MoveIt 2. MATLAB is an offline kinematics walkthrough. MATLAB R2026b Update 3 ran all three poses and exported the figure. See evidence/matlab-test.log and evidence/matlab-arm-poses.png. The walkthrough uses base MATLAB and runs independently of the ROS mission.

## Reading the plots

Ready keeps the arm above the cube. Grip lowers the end effector to the pickup height. Lift raises it for travel. The yaw angle faces the target, the shoulder and elbow reach its position, and the wrist cancels their combined pitch to keep the palm level. Forward kinematics reconstructs each joint solution and compares the tool-tip position to its target. The MATLAB check covers geometry. Gazebo trials cover contact, friction, base motion and delivery.

![Verified MATLAB arm poses](../../evidence/matlab-arm-poses.png)

See the [MATLAB folder guide](../../matlab/README.md) for the recorded angles, calculation steps and debugging examples.
