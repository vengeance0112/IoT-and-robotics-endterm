# Project architecture

The mission coordinator in `src/student_manipulator/student_manipulator/mission.py` sends navigation and arm goals, waits for their results, and checks that the cube actually moved. Each part of the software performs a small job.

## Build order

```mermaid
flowchart TD
    A["Model robot and room"] --> B["Connect Gazebo sensors and controllers"]
    B --> C["Localize and drive with Nav2"]
    B --> D["Find the cube with RGB-D"]
    C --> E["Align the base at pickup"]
    D --> E
    E --> F["Plan and run the grasp"]
    F --> G["Deliver, return and record results"]
    F --> H["Check arm geometry in MATLAB"]
```

## Who sends what

| Producer | Data | Consumer |
| --- | --- | --- |
| Gazebo through the ROS bridge | Clock, laser scan and RGB-D data | ROS nodes, localization and cube detection |
| Gazebo odometry and AMCL | Robot pose in the room | Nav2 and the mission coordinator |
| RGB-D detector | Cube position in the robot base frame | Base alignment and arm target calculation |
| Nav2 | Wheel velocity commands | Differential-drive controller |
| MoveIt and mission coordinator | Arm path and finger opening commands | Joint trajectory controllers |
| Gazebo cube pose | Lift height and final cube position | Mission verification |

The RGB-D detector uses color and depth to estimate the cube position. The simulated cube pose is used to verify the lift and release. The IMU is available as a separate sensor stream.

## Mission sequence

```mermaid
flowchart TD
    A["Wait for localization and Nav2"] --> B["Drive from blue X to yellow stand"]
    B --> C["Detect cube and center base"]
    C --> D["Lower open gripper, close and lift"]
    D --> E{"Cube physically lifted?"}
    E -->|Yes| F["Carry to green stand with one Nav2 goal"]
    E -->|Retry available| C
    E -->|Attempts exhausted| X["Report failure and stop"]
    F --> G["Lower, release and verify placement"]
    G --> H["Retract and return to blue X"]
```

See [Development phases](../PHASES.md) for files, commands and expected results.
