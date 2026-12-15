# Setup and run

## Prerequisites

Use Ubuntu 24.04 with ROS 2 Jazzy and its package repository configured. The simulation uses Gazebo Harmonic through the ROS integration packages, Nav2, MoveIt and ros2_control. A graphical Linux session or WSLg is needed for the windows. The optional arm walkthrough uses MATLAB, which was tested separately on Windows.

From the project directory, install the build and dependency tools:

```bash
sudo apt update
sudo apt install python3-colcon-common-extensions python3-rosdep liburdfdom-tools
source /opt/ros/jazzy/setup.bash
```

If rosdep has never been initialized on the machine, run `sudo rosdep init` once. Then install the package dependencies and build:

```bash
rosdep update
rosdep install --from-paths src --ignore-src -r -y --rosdistro jazzy
chmod +x build.sh run_demo.sh check_demo.sh
./build.sh
```

## Launch

| Command | Use |
| --- | --- |
| `./run_demo.sh rviz:=true` | Full mission with Gazebo and RViz |
| `./run_demo.sh gui:=false` | Full mission with Gazebo physics and terminal output |
| `./run_demo.sh mission:=false` | Bring up the robot and inspect components manually |

In a second terminal at the project root, run `./check_demo.sh` while the simulation is active. It checks the robot model, controllers, sensor topics and action servers. For individual ROS commands, run `source env.sh` in each terminal.

## Troubleshooting

- **Package missing**. Confirm the Jazzy repository is configured, rerun rosdep and rebuild.
- **No sensor messages**. Run the check script after the controller and bridge startup messages appear. Use the project environment in the terminal that reads topics.
- **Clock or transform errors at startup**. Stop any previous launch of this project and close its Gazebo server before starting a clean run.
- **Pickup retries**. Read the attempt number and lift verification in the mission log. The robot re-observes and realigns the cube before retrying.
