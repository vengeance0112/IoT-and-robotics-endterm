# Phase 5. Integration and testing

The main launch starts the robot, Nav2, MoveIt and the mission. The mission waits for localization and an active Nav2 navigator. It advances when an action succeeds or a sensor check passes. On timeout it cancels the active goal and commands zero base velocity.

Use [the demo guide](../DEMO_GUIDE.md) for the presentation and [the test report](../TEST_REPORT.md) for verified outcomes.

## Repeatability check

Start each trial with a fresh launch to reset the robot and cube. Look for pickup and lift confirmation, then one direct delivery goal, placement verification and completion. Preserve the log even if a run fails so it can be diagnosed. The three final trials used separate ROS and Gazebo discovery settings to avoid receiving data from old simulations.

## Reproduce and interpret the runs

Capture one log per fresh launch. The start time is the mission's first localization message. Record the timestamps for arrival at pickup, physical lift, arrival at the green stand, verified placement and completion. The elapsed values in the [verification report](../GRASP_VERIFICATION.md) use wall time and vary with host speed. A mission can complete after a retry, so always record the attempt number separately.
