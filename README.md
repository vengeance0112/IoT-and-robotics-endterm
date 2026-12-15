# Autonomous Mobile Manipulator with ROS 2

STET302 IoT and Robotics group project. A four-wheel robot leaves a blue X, finds a red cube on the yellow stand, picks it up, delivers it to the green stand, and returns to the X. The stands are 4.43 m apart. Gazebo simulates the robot and the contact between the gripper and the cube.

![The mobile manipulator in Gazebo](docs/images/robot.png)

## Run the demo

Install the ROS 2 Jazzy dependencies listed in [Setup](docs/SETUP.md). From the project directory, run:

```bash
./build.sh
./run_demo.sh rviz:=true
```

Gazebo shows the robot and the room. RViz shows the map, sensor readings and navigation path. Press Ctrl+C to stop. Relaunch to reset the robot and cube.

## How it works

```mermaid
flowchart LR
    S["Gazebo sensors"] --> L["LiDAR and localization"]
    S --> V["RGB-D cube detection"]
    L --> N["Nav2 and wheel control"]
    V --> M["Mission coordinator"]
    M --> N
    M --> A["MoveIt and arm control"]
    N --> G["Gazebo robot"]
    A --> G
    G --> C["Pickup and delivery checks"]
    C --> M
```

## Project guide

| Guide | What it covers |
| --- | --- |
| [Architecture](docs/01_ARCHITECTURE.md) | Build order, data flow and mission states |
| [Setup](docs/SETUP.md) | Dependencies, build, launch and troubleshooting |
| [Development phases](PHASES.md) | Design decisions, implementation and checks |
| [Group project planner](docs/PROJECT_PLANNER.md) | Suggested work split for four members |
| [Demo guide](docs/DEMO_GUIDE.md) | How to show the complete mission |
| [Grasp verification](docs/GRASP_VERIFICATION.md) | Three consecutive first-attempt pickups and full missions |
| [MATLAB walkthrough](docs/phases/06_matlab.md) | Ready, grip and lift poses |

The three repeatability runs used Gazebo physics with the graphical windows closed. The measured return error ranged from 2.6 cm to 5.3 cm. The mission uses a prebuilt map and a single red cube of known size.
