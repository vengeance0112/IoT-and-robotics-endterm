# Presentation and live demo

1. Open the deck. Start with the goal in one sentence. The robot moves one cube between two stands and returns home.
2. From the workspace run `./run_demo.sh`. Add `rviz:=true` for the map and scan.
3. In Gazebo, point out the four wheels, upright, arm and fingers. The blue X marks home. The robot drives to yellow, then directly across the room to green. The stands are 4.43 m apart.
4. Follow the terminal through navigation, camera detection, arm movement and the cube-height checks. State the observed result after the sequence finishes.
5. For one subsystem at a time, run `./run_demo.sh mission:=false`. Source `env.sh` in a second terminal. Run `ros2 run student_manipulator mission --ros-args -p use_sim_time:=true -p stage:=vision` for navigation plus detection. Change `vision` to `pickup` to also try the lift. Restart the simulator before each attempt.

Nav2 moves the base. The camera locates the cube. MoveIt plans the arm path and ros2_control executes it. The mission checks action results and actual cube movement.
For a backup walkthrough, show evidence/stations.png and evidence/direct-mission.txt. The direct route took 2 minutes 54 seconds with three grasp attempts.

## MATLAB viva demo

Run arm_walkthrough from the matlab directory. Point to Ready, Grip and Lift. The red dot is the target, and the blue segments show the arm geometry. Inverse kinematics calculates the angles. Forward kinematics checks that those angles place the tool tip at the target in the model. The presentation includes the exported figure for a quick walkthrough.
