# Autonomous Mobile Manipulator

**STET302 IoT and Robotics** Â· ROS 2 Jazzy Â· Gazebo Harmonic Â· Nav2 Â· MoveIt 2

[Mission flow](#autonomous-mission-flowchart) Â· [Setup](#setup-on-a-new-machine) Â· [Demo walkthrough](#demo-walkthrough) Â· [Test results](#verified-results) Â· [Project files](#repository-guide)

The robot leaves the blue X and drives around a gray obstacle to the yellow stand. It finds the red cube with RGB-D, lifts it with a parallel gripper, delivers it to the green stand, and returns home. The stands are 4.43 m apart. Gazebo models the contacts and gravity during pickup, transport, and release.

![Mobile manipulator driving beside the gray obstacle in Gazebo](docs/images/robot.png)

## Verified results

Three fresh Gazebo runs completed with the gray box blocking the straight pickup line. Each run picked up the cube on attempt 1, delivered it to green, and returned to X.

| Run | Successful pickup attempt | Lift height | Drop-off error | Return-to-X error | Total time |
| --- | ---: | ---: | ---: | ---: | ---: |
| [1](evidence/obstacle-trials/run-1.log) | 1 | 23.8 cm | 8.3 cm | 6.1 cm | 2:46 |
| [2](evidence/obstacle-trials/run-2.log) | 1 | 23.8 cm | 10.0 cm | 4.8 cm | 2:43 |
| [3](evidence/obstacle-trials/run-3.log) | 1 | 23.9 cm | 9.0 cm | 5.5 cm | 2:39 |

Position errors use final Gazebo poses. See the [route measurements and raw logs](docs/OBSTACLE_VERIFICATION.md).

## Autonomous mission flowchart

The robot leaves the blue X, drives around the obstacle, picks up the red cube from the yellow stand, carries it directly to the green stand, and returns to the X.

```mermaid
flowchart TD
    START(["Start at the blue X"]) --> READY["Wait for localization and Nav2"]
    READY --> PICKUP["Drive around the box to the yellow stand"]
    PICKUP --> ALIGN["Find the cube with RGB-D and center the base"]
    ALIGN --> GRASP["Lower the gripper, close the fingers, and lift"]
    GRASP --> LIFT{"Did the cube rise?"}
    LIFT -->|Yes| CARRY["Move the arm into its carry pose"]
    LIFT -->|No, attempts remain| RETRY["Open fingers and clear the camera view"]
    RETRY --> ALIGN
    LIFT -->|No, third attempt failed| STOP(["Stop the base and report failure"])
    CARRY --> DROP["Drive directly to the green stand"]
    DROP --> HELD{"Is the cube still held near the stand?"}
    HELD -->|Yes| RELEASE["Lower the cube, open fingers, and retract"]
    HELD -->|No| STOP
    RELEASE --> PLACED{"Is the cube on the green stand?"}
    PLACED -->|Yes| HOME["Back away and drive to the blue X"]
    PLACED -->|No| STOP
    HOME --> DONE(["Mission complete"])
```

Nav2 handles all three trips. Eligible navigation failures can be retried twice. At pickup, the camera guides alignment, MoveIt moves the arm, and the mission checks the cube's Gazebo position to confirm the lift. A missed lift triggers another camera observation and alignment before retrying. If a required step fails or times out, the mission reports the failure and stops the base.

See the [system architecture](docs/01_ARCHITECTURE.md) for the ROS data flow and controller connections.

<details>
<summary><strong>How the coordinate frames fit together</strong></summary>

- **`map`** is the room frame. AMCL publishes the transform from `map` to `odom`.
- **`odom`** tracks local motion. The demo bridges the simulated odometry transform to `base_link`.
- **`base_link`** moves with the chassis. Robot state publisher supplies the wheel, arm, finger and sensor frames.
- **`camera_optical`** uses Z as its forward direction. The detector projects pixels and depth into this frame and uses TF to send the resulting point to the mission in `base_link`.
- **Gazebo cube pose** supplies physical verification of the lift and placement. RGB-D supplies the grasp target.

</details>

## Setup on a new machine

### Docker setup on Ubuntu

Docker packages the ROS 2 Jazzy and Gazebo Harmonic simulation with Nav2,
MoveIt 2, RViz, the robot model and the mission code. It also works with
software rendering for laptops without a dedicated GPU.

Install Docker Engine on the Ubuntu laptop and make sure `docker version`
works. Then open a terminal on that laptop:

```bash
git clone https://github.com/vengeance0112/IoT-and-robotics-endterm.git
cd IoT-and-robotics-endterm
docker build -t stet302-mobile-manipulator:jazzy .
./docker/run.sh
```

The first build downloads the ROS and simulation dependencies. Subsequent
launches reuse the image. The default command opens Gazebo and RViz in the
Ubuntu desktop. For a terminal-only mission, use `./docker/run.sh --headless`.
Stop the mission with Ctrl+C and rerun the command to start from a fresh world.

See the [Docker setup and troubleshooting guide](docs/DOCKER.md) for display
access, checking ROS topics inside the container, rebuilding after edits and
checking for host clock issues. The MATLAB kinematics walkthrough remains
available in the repository and runs separately in a licensed MATLAB installation.

### Native Ubuntu or WSL setup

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

<details>
<summary><strong>Troubleshooting startup, discovery and grasping</strong></summary>

- **Dependency key or apt package missing.** Confirm the host uses Ubuntu 24.04 and the Jazzy repository is enabled. Run `sudo apt update` and retry rosdep.
- **Package found under the old name.** Use a fresh clone or fresh build directories. Build the `mobile_manipulator_demo` package and source its overlay.
- **Gazebo or RViz window absent.** Use a desktop session or WSLg for graphical mode. The headless launch can run the mission with the terminal.
- **Sensor topics missing in a second terminal.** Source `env.sh` there. The launch and diagnostic terminal must use the same ROS domain.
- **Clock or transform errors.** Stop earlier launch sessions for this project and close their Gazebo servers before starting a clean run.
- **A grasp retries.** Read the attempt number, camera estimate and physical lift check in the terminal. The mission can attempt the grasp up to three times.

</details>

## Obstacle detour

The gray box blocks the straight line from home to the pickup goal. The room map marks its footprint as occupied, and live LiDAR scans feed the Nav2 costmaps. Nav2 chooses a path through the open aisle inside the room after receiving the pickup goal.

![Recorded Nav2 plan and driven base track around the gray box](evidence/obstacle-route.png)

See the [detour setup, measurements and test evidence](docs/OBSTACLE_VERIFICATION.md).

## Demo walkthrough

![Gazebo room with the blue X, gray obstacle, yellow pickup stand and green delivery stand](docs/images/stations.png)

| When | What you see in Gazebo | What to check in the terminal or RViz |
| --- | --- | --- |
| Startup | Robot sits on the blue X | Navigator activates and the robot appears in the map frame |
| Obstacle detour | Robot goes around the gray box | Check the planned path and LiDAR scan in RViz |
| Pickup approach | Robot reaches yellow and aligns to the cube | RGB-D estimate and grasp attempt number |
| Grasp | Fingers close and the arm raises the cube | `Cube lift verified` and the measured height |
| Transport | Robot carries the cube across the room directly to green | One direct delivery goal |
| Release | Fingers open and the arm retracts | `Delivery verified` with the settled cube position |
| Finish | Robot returns to the blue X | `MISSION COMPLETE` and estimated home error |

<details>
<summary><strong>Inspect the running system from another terminal</strong></summary>

From the project root, run:

```bash
./check_demo.sh
source env.sh
ros2 control list_controllers
ros2 lifecycle get /bt_navigator
ros2 action list -t
ros2 topic echo /mission/status
```

Press Ctrl+C to stop the status subscriber. To check the cube position separately, run `ros2 topic echo /cube_pose --once`. Use `./run_demo.sh mission:=false` for subsystem inspection without starting the automatic mission.

</details>

<details>
<summary><strong>See the recorded milestone times</strong></summary>

Times are elapsed from the first mission log in each fresh Gazebo run.

| Run | Pickup arrival | Lift verified | Delivery arrival | Placement verified | Home |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 0:33 | 0:48 | 1:44 | 1:51 | 2:46 |
| 2 | 0:28 | 0:43 | 1:39 | 1:46 | 2:43 |
| 3 | 0:29 | 0:43 | 1:36 | 1:44 | 2:39 |

See the [obstacle verification report](docs/OBSTACLE_VERIFICATION.md) for linked logs and measurement details.

</details>

## Repository guide

| Guide | Contents |
| --- | --- |
| [System architecture](docs/01_ARCHITECTURE.md) | Build order, data flow and mission states |
| [Build phases](PHASES.md) | Implementation notes from model through validation |
| [Joints and connections](docs/JOINTS_AND_CONNECTIONS.md) | Link tree, mechanical connections, joint motion and control |
| [Command reference](docs/command.md) | Linux, ROS 2, and Gazebo commands for running and debugging the demo |
| [ROS interfaces](docs/ROS_INTERFACES.md) | Topics, actions and commands to inspect the running robot |
| [Verification and debugging](docs/VERIFICATION_AND_DEBUGGING.md) | Test checks, observed problems, fixes and follow-up evidence |
| [Parts and degrees of freedom](docs/PARTS_AND_DOF.md) | Part-by-part dimensions, masses, sensors, and movement count |
| [Calculations and theory](docs/calculations.md) | Worked examples for drive, perception, arm kinematics, grasping, and test results |
| [Component measurements](docs/COMPONENT_MEASUREMENTS.md) | Dimensions, masses, placements, sensor settings and design reasons |
| [Project planner](docs/PROJECT_PLANNER.md) | Proposed four-person ownership, dependencies and reviews |
| [Demo guide](docs/DEMO_GUIDE.md) | Live walkthrough and inspection commands |
| [Obstacle verification](docs/OBSTACLE_VERIFICATION.md) | Current layout, route, live LiDAR and full mission results |
| [Grasp tuning report](docs/GRASP_VERIFICATION.md) | Historical grasp benchmark and raw evidence |
| [MATLAB arm walkthrough](docs/phases/06_matlab.md) | Ready, grip and lift positions |
