# Phase 1. Robot and world

The four driven wheels sit under a rectangular chassis. A separate upright supports the arm. Xacro gives each link its shape, collision volume and inertia. The arm rotates at yaw, shoulder, elbow and wrist. The two gripper fingers slide toward each other.

```bash
source env.sh
xacro src/mobile_manipulator_demo/description/robot.urdf.xacro > /tmp/stet302_robot.urdf
check_urdf /tmp/stet302_robot.urdf
```

In Gazebo, look for the yellow pickup stand, green drop-off stand and red cube. The gray box blocks the straight pickup line. Its SDF collision footprint is also marked occupied on the room map.

## Files and dimensions

- `description/robot.urdf.xacro` defines the base, joints, wheels, sensors and gripper.
- `description/gazebo.xacro` adds the simulation plugins and sensor configuration.
- `worlds/lab.sdf` defines the room, obstacle, visual X, stands and movable cube.
- `config/lab.pgm` and `config/lab.yaml` define the map image and its origin. When moving a stand, update the map and the mission goals together.

![The pickup stand, gray obstacle, delivery stand and blue X in Gazebo](../images/stations.png)

## Model checks

The visual geometry controls appearance, the collision geometry controls contact, and the inertial values control how the simulated body reacts to forces. The four continuous wheel joints share an axle direction. The four arm hinges and two sliding fingers use separate names so the trajectory controllers can bind to them. Confirm the fingertips can reach both stand surfaces without the chassis touching either platform. See the [component table](../COMPONENT_MEASUREMENTS.md) for masses, dimensions, joint limits and sensor mount positions.
