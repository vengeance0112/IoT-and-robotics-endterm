# Autonomous Mobile Manipulator

**STET302 IoT and Robotics** Â· ROS 2 Jazzy Â· Gazebo Harmonic Â· Nav2 Â· MoveIt 2

[Architecture](#end-to-end-architecture) Â· [Setup](#setup-on-a-new-machine) Â· [Demo walkthrough](#demo-walkthrough) Â· [Test results](#verified-results) Â· [Project files](#repository-guide)

The robot drives from the blue X to the yellow stand, finds a red cube using RGB-D, picks it up with a parallel gripper, carries it directly to the green stand, and returns home. The stands are 4.43 m apart. Gazebo models the contacts and gravity during pickup, transport, and release.

![Mobile manipulator in Gazebo](docs/images/robot.png)

## Verified results

Three fresh headless Gazebo runs completed on the final grasp configuration. Each succeeded on its first physical pickup attempt and completed delivery and return. Timing is wall-clock elapsed time from the mission's first log to completion.

| Run | Pickup | Drop-off error | Return-to-X error | Time |
| --- | --- | ---: | ---: | ---: |
| 1 | First attempt | 10.7 cm | 4.6 cm | 2:43 |
| 2 | First attempt | 8.8 cm | 5.3 cm | 2:33 |
| 3 | First attempt | 9.8 cm | 2.6 cm | 2:38 |

Position errors are distances measured from Gazebo poses to the center of the green stand or blue X. They are separate from AMCL's localization estimate. See the [timelines, calculations and raw logs](docs/GRASP_VERIFICATION.md).

## End-to-end architecture

The launch starts the simulation and autonomy stack. The robot uses LiDAR to estimate its position on a prebuilt map, and RGB-D to locate the cube relative to its base. Separate feedback paths confirm whether the navigation goal finished, whether the gripper lifted the object, and where the cube settled after release.

```mermaid
flowchart TD
    subgraph Start["1 Â· Launch and model"]
        direction LR
        START["run_demo.sh"] --> LAUNCH["demo.launch.py"]
        URDF["Robot Xacro and joint definitions"] --> RSP["Robot state publisher"]
        WORLD["Room SDF and robot model"] --> GZ["Gazebo physics"]
        LAUNCH --> RSP
        LAUNCH --> GZ
    end

    subgraph Sense["2 Â· Sensors and pose estimation"]
        direction LR
        BRIDGE["ROS â†” Gazebo bridge"]
        CLOCK["ROS simulation clock"]
        AMCL["AMCL localization"]
        MAP["Map server and room map"]
        TF["TF Â· map â†’ odom â†’ base and sensors"]
        RGBD["Cube detector Â· red pixels and depth"]
        TARGET["Cube position in base frame"]
        IMU["IMU topic for inspection"]
        BRIDGE --> CLOCK
        BRIDGE -->|Scan| AMCL
        MAP --> AMCL
        AMCL -->|Map to odom| TF
        BRIDGE -->|Gazebo odometry transform| TF
        BRIDGE -->|Color, depth and camera calibration| RGBD
        BRIDGE --> IMU
        TF --> RGBD
        RGBD --> TARGET
    end

    subgraph Decide["3 Â· Mission and planning"]
        direction LR
        READY["Localization and active navigator"]
        MISSION["Mission coordinator"]
        NAV["Nav2 global planner and local controller"]
        IK["Geometric arm target calculation"]
        MOVEIT["MoveIt and OMPL trajectory planning"]
        READY --> MISSION
        MISSION -->|Pickup, direct delivery, home| NAV
        MISSION -->|Pre-grasp, lift, carry and place| IK
        IK --> MOVEIT
        NAV -->|Navigation result| MISSION
        MOVEIT -->|Motion result| MISSION
    end

    subgraph Act["4 Â· Control and physical feedback"]
        direction LR
        DRIVE["Drive controller Â· four wheels"]
        ARM["Arm trajectory controller Â· four joints"]
        HAND["Hand trajectory controller Â· two fingers"]
        CONTROL["Gazebo ros2_control interface"]
        JOINTS["Joint-state broadcaster"]
        CHECK["Measured lift, payload retention and release"]
        DRIVE --> CONTROL
        ARM --> CONTROL
        HAND --> CONTROL
        CONTROL --> JOINTS
    end

    subgraph Observe["5 Â· Operator display"]
        direction LR
        RVIZ["RViz Â· model, map, scan and navigation path"]
        LOG["Terminal Â· mission stages and measured results"]
    end

    LAUNCH --> READY
    GZ -->|Clock, scan, RGB-D, IMU and poses| BRIDGE
    CLOCK --> MISSION
    RSP -->|Robot link frames| TF
    JOINTS -->|Joint positions| RSP
    JOINTS --> MOVEIT
    TF --> READY
    TF --> NAV
    MAP --> NAV
    BRIDGE -->|Scan for obstacles| NAV
    TARGET --> MISSION
    NAV -->|Stamped velocity| DRIVE
    MISSION -->|Local alignment and stand clearance| DRIVE
    MOVEIT -->|Arm trajectory| ARM
    MISSION -->|Open and close| HAND
    CONTROL -->|Wheel, arm and finger commands| GZ
    BRIDGE -->|Cube pose used for verification| CHECK
    CHECK -->|Confirmed or retry| MISSION
    TF --> RVIZ
    MAP --> RVIZ
    NAV --> RVIZ
    BRIDGE -->|Scan| RVIZ
    MISSION --> LOG

    classDef simulation fill:#17465c,stroke:#69c5e4,color:#fff
    classDef decision fill:#264d3b,stroke:#78dba9,color:#fff
    classDef evidence fill:#55382a,stroke:#f4bf78,color:#fff
    class GZ,BRIDGE,CONTROL simulation
    class MISSION,NAV,MOVEIT decision
    class CHECK,RVIZ,LOG evidence
```

### Mission sequence and retry behavior

```mermaid
flowchart TD
    A["Wait for localization and Nav2"] --> B["Drive from the X to the yellow stand"]
    B --> C["Use RGB-D to center the cube"]
    C --> D["Lower gripper, close, settle and lift"]
    D --> E{"Cube rose in Gazebo?"}
    E -->|Yes| F["Carry pose and one direct Nav2 goal to green"]
    E -->|Miss with attempts remaining| C
    E -->|Attempts exhausted| X["Report failure and stop the base"]
    F --> G["Check that the cube is still held"]
    G --> H["Lower, release and retract"]
    H --> I{"Cube settled on the stand?"}
    I -->|Yes| J["Clear the stand and drive to the X"]
    I -->|No| X
    J --> K["Report mission completion"]
```

<details>
<summary><strong>How the coordinate frames fit together</strong></summary>

- **`map`** is the room frame. AMCL publishes the transform from `map` to `odom`.
- **`odom`** tracks local motion. The demo bridges the simulated odometry transform to `base_link`.
- **`base_link`** moves with the chassis. Robot state publisher supplies the wheel, arm, finger and sensor frames.
- **`camera_optical`** uses Z as its forward direction. The detector projects pixels and depth into this frame and uses TF to send the resulting point to the mission in `base_link`.
- **Gazebo cube pose** supplies physical verification of the lift and placement. RGB-D supplies the grasp target.

</details>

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

<details>
<summary><strong>Troubleshooting startup, discovery and grasping</strong></summary>

- **Dependency key or apt package missing.** Confirm the host uses Ubuntu 24.04 and the Jazzy repository is enabled. Run `sudo apt update` and retry rosdep.
- **Package found under the old name.** Use a fresh clone or fresh build directories. Build the `mobile_manipulator_demo` package and source its overlay.
- **Gazebo or RViz window absent.** Use a desktop session or WSLg for graphical mode. The headless launch can run the mission with the terminal.
- **Sensor topics missing in a second terminal.** Source `env.sh` there. The launch and diagnostic terminal must use the same ROS domain.
- **Clock or transform errors.** Stop earlier launch sessions for this project and close their Gazebo servers before starting a clean run.
- **A grasp retries.** Read the attempt number, camera estimate and physical lift check in the terminal. The mission can attempt the grasp up to three times.

</details>

## Demo walkthrough

![Gazebo room with the blue X, yellow pickup stand and green delivery stand](docs/images/stations.png)

| When | What you see in Gazebo | What to check in the terminal or RViz |
| --- | --- | --- |
| Startup | Robot sits on the blue X | Navigator activates and the robot appears in the map frame |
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

Times below are elapsed from the first mission log in each fresh headless Gazebo run.

| Run | At pickup | Lift verified | At drop-off | Release verified | Home |
| --- | ---: | ---: | ---: | ---: | ---: |
| [1](evidence/repeatability/F-1.log) | 0:22 | 0:38 | 1:39 | 1:47 | 2:43 |
| [2](evidence/repeatability/F-2.log) | 0:21 | 0:37 | 1:30 | 1:37 | 2:33 |
| [3](evidence/repeatability/F-3.log) | 0:22 | 0:38 | 1:33 | 1:41 | 2:38 |

For the error calculations and links to the final cube and robot poses, see the [grasp verification report](docs/GRASP_VERIFICATION.md).

</details>

## Repository guide

| Guide | Contents |
| --- | --- |
| [System architecture](docs/01_ARCHITECTURE.md) | Build order, data flow and mission states |
| [Build phases](PHASES.md) | Implementation notes from model through validation |
| [Joints and connections](docs/JOINTS_AND_CONNECTIONS.md) | Link tree, mechanical connections, joint motion and control |
| [ROS interfaces](docs/ROS_INTERFACES.md) | Topics, actions and commands to inspect the running robot |
| [Verification and debugging](docs/VERIFICATION_AND_DEBUGGING.md) | Test checks, observed problems, fixes and follow-up evidence |
| [Parts and degrees of freedom](docs/PARTS_AND_DOF.md) | Part-by-part dimensions, masses, sensors, and movement count |
| [Calculations and theory](docs/calculations.md) | Worked examples for drive, perception, arm kinematics, grasping, and test results |
| [Component measurements](docs/COMPONENT_MEASUREMENTS.md) | Dimensions, masses, placements, sensor settings and design reasons |
| [Project planner](docs/PROJECT_PLANNER.md) | Proposed four-person ownership, dependencies and reviews |
| [Demo guide](docs/DEMO_GUIDE.md) | Live walkthrough and inspection commands |
| [Verification report](docs/GRASP_VERIFICATION.md) | Results, intermediate timings and evidence links |
| [MATLAB arm walkthrough](docs/phases/06_matlab.md) | Ready, grip and lift positions |
