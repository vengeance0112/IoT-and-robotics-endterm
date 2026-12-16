# Component dimensions, masses and design choices

These are nominal simulation model values. Dimensions are in metres and masses are in kilograms unless indicated. Box dimensions are listed as X × Y × Z in the link frame. X is forward, Y is sideways and Z is upward for the robot base. The robot model lives in [robot.urdf.xacro](../src/mobile_manipulator_demo/description/robot.urdf.xacro). The room and cube are in [lab.sdf](../src/mobile_manipulator_demo/worlds/lab.sdf).

## Robot links

| Component | Count | Dimensions per component | Mass per component | Why it is there |
| --- | ---: | --- | ---: | --- |
| Chassis | 1 | 0.370 × 0.280 × 0.070 | 3.000 | Supports the drivetrain and arm. Most of the model mass sits low. |
| Arm mount | 1 | 0.080 × 0.100 × 0.130 | 0.400 | Raises the arm so the fingers can approach the stand from above. |
| Wheel | 4 | 0.065 radius, 0.035 width | 0.180 | Enables four-wheel differential drive with two powered wheels per side. |
| Turret | 1 | 0.055 × 0.055 × 0.035 | 0.140 | Turns the arm to line up with the target across the base heading. |
| Upper arm | 1 | 0.180 × 0.034 × 0.034 | 0.190 | Provides the first reach segment from shoulder to elbow. |
| Forearm | 1 | 0.160 × 0.030 × 0.030 | 0.140 | Extends the gripper position and lets the arm fold during travel. |
| Palm | 1 | 0.032 × 0.125 × 0.032 | 0.100 | Holds the parallel fingers and provides a fixed wrist link. |
| Finger | 2 | 0.096 × 0.012 × 0.038 | 0.055 | Offers a long contact surface along the cube and closes from both sides. |
| LiDAR housing | 1 | 0.065 × 0.065 × 0.035 | 0.090 | Holds the planar range sensor above the chassis. |
| RGB-D housing | 1 | 0.034 × 0.065 × 0.031 | 0.070 | Places the camera forward and off center to view the pickup area. |
| Camera optical frame and IMU frame | 2 frames | Frame-only links | No separate mass specified | Define coordinate references for optical projection and IMU messages. |

**Total explicit robot link mass is 4.960 kg**. The 0.023 kg payload is separate. Gazebo computes weight from mass and gravity. This project uses modeled masses and contact parameters.

## Wheel, arm and gripper geometry

- Wheel centers are at X = ±0.115, Y = ±0.160 and Z = 0.065 relative to the base. This gives a 0.230 m wheelbase and 0.320 m track. The wheel axle points along Y.
- The arm mount origin is at (0.105, 0, 0.111). The turret sits 0.130 m above that origin. The shoulder sits another 0.035 m above it, giving a nominal 0.276 m shoulder height.
- Shoulder-to-elbow length is 0.180 m and elbow-to-wrist length is 0.160 m. The arm geometry uses a 0.073 m wrist-to-grip-center offset for target calculations. The actual reachable region depends on joint limits and collision checking.
- Each finger starts at Y = ±0.055 and moves inward up to 0.040 m. The nominal open inside gap is 0.098 m for a 0.050 m cube. Motion stops against the cube through simulated contact.
- Box links derive diagonal inertia from their dimensions and masses. Wheels use explicit diagonal inertias in the Xacro. Contact settings approximate directional tire grip and higher grip at the fingers.

| Joint | Motion | Limits |
| --- | --- | --- |
| Wheel joints | Continuous rotation about Y | No position bounds |
| Turret yaw | Rotation about Z | −1.40 to 1.40 rad |
| Shoulder | Rotation about Y | −1.80 to 1.40 rad |
| Elbow | Rotation about Y | −0.10 to 2.65 rad |
| Wrist | Rotation about Y | −2.25 to 1.50 rad |
| Left and right fingers | Inward linear motion along Y | 0 to 0.040 m each |

The arm joint effort and velocity limits are 18 N·m and 2 rad/s. Finger limits are 15 N and 0.1 m/s.

## Sensors and frames

Settings come from [gazebo.xacro](../src/mobile_manipulator_demo/description/gazebo.xacro). Frequencies are requested simulation rates.

| Sensor | Base-relative position in m | Configuration | Role |
| --- | --- | --- | --- |
| LiDAR | (−0.080, 0, 0.158) | 360 samples over 360°, 10 Hz, 0.08 to 8 m, 0.01 m range resolution | Scans walls and obstacles for localization and navigation. |
| RGB-D camera | (0.180, −0.085, 0.250) | 320 × 240, 8 Hz, 1.2 rad horizontal field of view, 0.05 to 5 m clipping, 0.31 rad mount pitch | Identifies the red target and recovers depth near pickup. |
| IMU | (0, 0, 0.100) | 25 Hz | Publishes inertial data as a separate stream. |

## World objects and stations

Coordinates are Gazebo world positions. Static fixtures have no explicit mass and stay fixed. The X is a visual marker.

| Object | Count | Dimensions per object in m | Center or placement in m | Mass and purpose |
| --- | ---: | --- | --- | --- |
| Floor | 1 | 5.300 × 4.300 × 0.100 | (0, 0, −0.050) | Static support, with the top at Z = 0 |
| North and south walls | 2 | 5.150 × 0.150 × 0.540 | (0, ±2.000, 0.270) | Static boundaries for range sensing and navigation |
| East and west walls | 2 | 0.150 × 4.000 × 0.540 | (±2.500, 0, 0.270) | Static boundaries for range sensing and navigation |
| Obstacle | 1 | 0.500 × 0.550 × 0.540 | (-0.150, -1.220, 0.270) | Blocks the straight pickup line and leaves an aisle on the room-interior side |
| Yellow pickup stand | 1 | 0.290 × 0.360 × 0.115 | (1.850, −1.220, 0.0575) | Static support at the arm's pickup height |
| Green delivery stand | 1 | 0.320 × 0.400 × 0.115 | (−1.850, 1.220, 0.0575) | Static support with a larger landing area |
| Red cube | 1 | 0.050 × 0.050 × 0.050 | Spawn at (1.820, −1.220, 0.1405) | 0.023 kg, movable payload sized for the gripper |
| Blue X | 2 strokes | 0.840 × 0.085 × 0.002 | (−1.450, −1.220, 0.002), yaw ±45° | Visual-only start and finish marker |

The stand centers are 4.43 m apart. The Nav2 goals are base positions in front of the stands, so the arm can reach without driving into a platform. The map uses cells 0.025 m wide.
