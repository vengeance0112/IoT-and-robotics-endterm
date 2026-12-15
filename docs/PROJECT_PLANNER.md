# Four-person project planner

Use this proposed work split to coordinate reviews and presentation practice. Record actual contributions with the group before submission.

| Role | Assigned work | Handoff |
| --- | --- | --- |
| Member 1 | Model the chassis, arm, gripper, room and stands | Share the robot description and demonstrate the spawned model |
| Member 2 | Configure sensors, wheel control, localization and the direct route | Show the laser scan, map and the three Nav2 goals |
| Member 3 | Implement RGB-D detection, alignment, arm planning and grasp checks | Demonstrate physical pickup, retry logic and release |
| Member 4 | Coordinate launch, end-to-end testing, MATLAB and documentation | Share launch instructions, measured results and presentation |

## Reviews

1. Members 1 and 2 confirm the robot, frames, map and station coordinates line up.
2. Members 2 and 3 check that the base stops within arm reach at both stands.
3. Members 3 and 4 check the lift and release against Gazebo measurements.
4. All four rehearse the full mission and review the evidence before submission.

## Milestones and dependencies

| Milestone | Working agreement | Review evidence |
| --- | --- | --- |
| Scene and geometry | Member 1 records stand, wheel and joint positions. Member 2 uses them to check map alignment. | Gazebo scene and component table |
| Localization and drive | Member 2 checks TF, scans and controller readiness before testing goals. | Controller list and achieved goals |
| Camera and grasp | Member 3 receives the docking geometry and verifies reach, contact and retry handling. | Detection, lift and placement messages |
| Integration | Member 4 runs fresh launches and checks that reported errors use Gazebo ground truth. | Three logs and pose files |
| Review | All four inspect the commands from the README and explain their part of the mission. | Build instructions, report and recorded contributions |

Record actual contributions with the group's names before submission. For each entry, note the file, scene change, test, or written section that the member completed.
