# Phase 6. MATLAB walkthrough

Open the workspace's `matlab` directory in MATLAB and run `arm_walkthrough`. The three plots visualize the same link lengths and level-palm geometry used by the robot mission. Each pose is checked by applying forward kinematics to the recovered joint angles.

The exam simulation runs in Gazebo with ROS 2, Nav2 and MoveIt 2. MATLAB is an offline kinematics walkthrough. MATLAB R2026b Update 3 ran all three poses and exported the figure. See evidence/matlab-test.log and evidence/matlab-arm-poses.png. The walkthrough uses base MATLAB and runs independently of the ROS mission.
