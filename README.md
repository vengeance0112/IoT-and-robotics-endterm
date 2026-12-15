# Autonomous Mobile Manipulator with ROS 2

STET302 IoT and Robotics group project. The robot drives from the blue X to the yellow stand, finds a red cube using RGB-D, picks it up with a parallel gripper, carries it directly to the green stand, and returns home. The stands are 4.43 m apart. Gazebo models the contacts and gravity during pickup, transport, and release.

![Mobile manipulator in Gazebo](docs/images/robot.png)

## Quick results

Three fresh headless Gazebo runs completed on the final grasp configuration. Each succeeded on its first physical pickup attempt and completed delivery and return. Timing is wall-clock elapsed time from the mission's first log to completion.

| Run | Pickup | Drop-off error | Return-to-X error | Time |
| --- | --- | ---: | ---: | ---: |
| 1 | First attempt | 10.7 cm | 4.6 cm | 2:43 |
| 2 | First attempt | 8.8 cm | 5.3 cm | 2:33 |
| 3 | First attempt | 9.8 cm | 2.6 cm | 2:38 |

Position errors are distances measured from Gazebo poses to the center of the green stand or blue X. They are separate from AMCL's localization estimate. See the [timelines, calculations and raw logs](docs/GRASP_VERIFICATION.md).

## Setup on a new machine

### 1. Choose the environment

Use Ubuntu 24.04 with ROS 2 Jazzy and Gazebo Harmonic. On Windows, open an Ubuntu 24.04 WSL terminal and clone into the Linux filesystem. Gazebo and RViz windows need a graphical Linux session or WSLg. MATLAB is optional and runs independently.

Follow the [ROS 2 Jazzy Ubuntu installation guide](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html) to configure the ROS apt repository. The [Gazebo compatibility guide](https://gazebosim.org/docs/harmonic/ros_installation/) explains the Jazzy and Harmonic pairing.

### 2. Install the system packages

```bash
sudo apt update
sudo apt install git ros-jazzy-desktop ros-dev-tools liburdfdom-tools
source /opt/ros/jazzy/setup.bash
```

### 3. Clone and install project dependencies

```bash
git clone https://github.com/vengeance0112/IoT-and-robotics-endterm.git
cd IoT-and-robotics-endterm
```

Run `sudo rosdep init` once if rosdep has never been initialized on this system. Then run:

```bash
rosdep update
rosdep install --from-paths src --ignore-src --rosdistro jazzy -y
rosdep check --from-paths src --ignore-src --rosdistro jazzy
```

The complete dependency manifest is [package.xml](src/mobile_manipulator_demo/package.xml). Rosdep installs the packages used by the simulation:

| Dependency group | Purpose |
| --- | --- |
| Gazebo ROS integration and Gazebo ros2_control | Spawn the robot, bridge data, run the physics controllers |
| robot_state_publisher, Xacro and TF2 | Expand the robot model and publish frame transforms |
| ros2_control controllers | Apply wheel commands, arm trajectories and gripper commands |
| Nav2, AMCL and map server | Localize and drive between the three goals |
| MoveIt, OMPL and trajectory execution | Plan and execute arm joint motion |
| rclpy, OpenCV, NumPy and cv_bridge | Coordinate the mission and estimate a 3D cube position |
| RViz | Display robot, map, sensors and navigation |

### 4. Build and launch

```bash
./build.sh
./run_demo.sh rviz:=true
```

Wait for localization and controller activation. Keep the terminal visible for pickup, delivery and completion messages. Gazebo shows the physical scene. RViz shows ROS state and the navigation map. Press Ctrl+C in the launch terminal to stop the simulation and relaunch for a fresh robot and cube.

| Command | Use |
| --- | --- |
| `./run_demo.sh rviz:=true` | Full mission with Gazebo and RViz |
| `./run_demo.sh gui:=false` | Full mission with Gazebo physics and terminal output |
| `./run_demo.sh mission:=false` | Bring up the robot and inspect components manually |

From a second terminal in the project root, run `./check_demo.sh` while the simulation is active. It checks model parsing, controllers, sensor messages and action servers. For individual ROS commands, run `source env.sh` in that terminal first.

### Troubleshooting

- **Dependency key or apt package missing.** Confirm the host uses Ubuntu 24.04 and the Jazzy repository is enabled. Run `sudo apt update` and retry rosdep.
- **Package found under the old name.** Use a fresh clone or fresh build directories. Build the `mobile_manipulator_demo` package and source its overlay.
- **Gazebo or RViz window absent.** Use a desktop session or WSLg for graphical mode. The headless launch can run the mission with the terminal.
- **Sensor topics missing in a second terminal.** Source `env.sh` there. The launch and diagnostic terminal must use the same ROS domain.
- **Clock or transform errors.** Stop earlier launch sessions for this project and close their Gazebo servers before starting a clean run.
- **A grasp retries.** Read the attempt number, camera estimate and physical lift check in the terminal. The mission can attempt the grasp up to three times.

## How the system moves the cube

```mermaid
flowchart LR
    S["Gazebo sensors"] --> L["LiDAR and localization"]
    S --> V["RGB-D cube detector"]
    L --> N["Nav2 and drive controller"]
    V --> M["Mission coordinator"]
    M --> N
    M --> A["MoveIt and joint controllers"]
    N --> G["Gazebo robot"]
    A --> G
    G --> C["Physical lift and release checks"]
    C --> M
```

The cube detector uses RGB-D to choose the target. Gazebo pose data verifies the lift and placement. AMCL uses LiDAR and simulated odometry in a prebuilt map. The IMU is published as a separate stream. The scene uses one cube of known color and size.

## Repository guide

| Guide | Contents |
| --- | --- |
| [System architecture](docs/01_ARCHITECTURE.md) | Build order, data flow and mission states |
| [Build phases](PHASES.md) | Implementation notes from model through validation |
| [Joints and connections](docs/JOINTS_AND_CONNECTIONS.md) | Link tree, mechanical connections, joint motion and control |
| [ROS interfaces](docs/ROS_INTERFACES.md) | Topics, actions and commands to inspect the running robot |
| [Verification and debugging](docs/VERIFICATION_AND_DEBUGGING.md) | Test checks, observed problems, fixes and follow-up evidence |
| [Parts and degrees of freedom](docs/PARTS_AND_DOF.md) | Part-by-part dimensions, masses, sensors, and movement count |
| [Component measurements](docs/COMPONENT_MEASUREMENTS.md) | Dimensions, masses, placements, sensor settings and design reasons |
| [Project planner](docs/PROJECT_PLANNER.md) | Proposed four-person ownership, dependencies and reviews |
| [Demo guide](docs/DEMO_GUIDE.md) | Live walkthrough and inspection commands |
| [Verification report](docs/GRASP_VERIFICATION.md) | Results, intermediate timings and evidence links |
| [MATLAB arm walkthrough](docs/phases/06_matlab.md) | Ready, grip and lift positions |
