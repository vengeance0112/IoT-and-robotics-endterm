# Run the simulation using Docker

Docker packages the Linux ROS environment, Gazebo Harmonic, RViz, Nav2, MoveIt,
and the project's own source code in one image. The host only needs Docker and,
for a visual demonstration, an active Linux desktop with X11 or XWayland.
A headless mode also works without a desktop.

## 1. Prepare the Ubuntu laptop

Install Docker Engine using the [Ubuntu installation guide](https://docs.docker.com/engine/install/ubuntu/).
Install Git and X11 authentication utilities if needed:

```bash
sudo apt update
sudo apt install git xauth
docker version
```

If Docker is configured to require sudo, use the equivalent commands with
`sudo docker`, or set up Docker access using the installation guide before
running the helper script. The image is based on the
[official ROS Jazzy image](https://hub.docker.com/_/ros) and uses Ubuntu 24.04
inside the container. The host Ubuntu release can differ as long as Docker and
the desktop are compatible.

## 2. Build the image

```bash
git clone https://github.com/vengeance0112/IoT-and-robotics-endterm.git
cd IoT-and-robotics-endterm
docker build -t stet302-mobile-manipulator:jazzy .
```

Allow several gigabytes of free disk space and a stable internet connection for
the first build. The dependency installation reads the ROS package manifest.
Colcon then builds the project inside the image. Rebuilding after changes
normally reuses the downloaded dependency layer.

## 3. Start a mission

| Command | Purpose |
| --- | --- |
| `./docker/run.sh` | Gazebo, RViz and the complete automatic mission |
| `./docker/run.sh rviz:=false` | Gazebo and the mission, with RViz disabled |
| `./docker/run.sh mission:=false` | Start the robot and controllers for manual inspection |
| `./docker/run.sh --headless` | Complete mission with a virtual display and no visible GUI |
| `docker stop stet302-demo` | Stop the running container from a second terminal |

The graphical launch forwards the current desktop display and its X11
authentication cookie to the container. It does not need a privileged container
or access to the host Docker socket. Software OpenGL is enabled so no GPU
configuration is needed. Keep Gazebo at a reasonable window size if the host
renders through its CPU.

The headless launch starts a virtual display because the simulated RGB-D
camera and laser still require rendering. It runs the same physics and
mission checks as the graphical launch.

## 4. Inspect and repeat the simulation

Open a second terminal while the simulation is running:

```bash
docker exec -it stet302-demo bash
source /workspace/env.sh
./check_demo.sh
ros2 control list_controllers
ros2 topic echo /mission/status
```

Exit the diagnostic shell with Ctrl+D. Press Ctrl+C in the launch terminal to
stop the container. Run the same launch command again to reset the world.
The normal obstacle, cube and home positions are part of the packaged map
and world. The launch does not modify the repository on the host.

After editing the code, rebuild the image:

```bash
docker build -t stet302-mobile-manipulator:jazzy .
./docker/run.sh
```

## 5. Troubleshooting

- If Docker cannot connect to its daemon, check that Docker is running and the
  current user can use it.
- If the GUI cannot connect to the display, verify `echo "$DISPLAY"` and
  `xauth list` in your logged-in Ubuntu desktop terminal. Install xauth if
  necessary. Use the headless option when connecting by SSH or from a server
  without a display.
- If Gazebo freezes and jumps while the physics keeps moving, check the host
  system clock as well as CPU and memory. Containers share the host kernel's
  wall clock. Docker packages the software environment but cannot correct
  repeated host clock jumps.
- On the previous WSL host, Ubuntu's time-sync service conflicted with the
  virtual machine clock. Disabling that service on that particular WSL
  instance resolved the issue. A native Ubuntu laptop should keep its normal
  time synchronization unless the same conflict is actually diagnosed.
- Run `docker stats stet302-demo` from the host to inspect CPU and RAM, and
  use the commands in [command.md](command.md) from inside the container to
  inspect the ROS stack.

## MATLAB

The container packages the ROS simulation, including all runtime sensors and
controllers. The optional arm geometry script is in the repository's
`matlab` folder. MATLAB is licensed separately and is not included in the
Docker image. See [the offline MATLAB walkthrough](../matlab/README.md).
