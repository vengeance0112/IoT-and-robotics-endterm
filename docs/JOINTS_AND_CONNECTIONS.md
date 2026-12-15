# Robot joints and mechanical connections

The robot is a tree of rigid links joined by fixed, continuous, revolute and prismatic joints. `base_link` is the root. Four wheel branches move the base, one serial arm branch carries the gripper, and fixed sensor branches supply the data used during driving and pickup. The exact transforms and axes come from [robot.urdf.xacro](../src/mobile_manipulator_demo/description/robot.urdf.xacro). See [Component measurements](COMPONENT_MEASUREMENTS.md) for masses, geometry and sensor settings.

## Read the tree

```mermaid
flowchart TD
    B["base_link"] --> W["Four continuous wheel joints"]
    B --> M["Fixed arm_mount"]
    B --> L["Fixed laser_link"]
    B --> C["Fixed camera_link"]
    C --> O["Fixed camera_optical"]
    B --> I["Fixed imu_link"]
    M --> Y["Yaw joint and turret"]
    Y --> S["Shoulder joint and upper arm"]
    S --> E["Elbow joint and forearm"]
    E --> P["Wrist joint and palm"]
    P --> F["Left sliding finger"]
    P --> R["Right sliding finger"]
```

A joint origin is the location of the child joint in the parent frame at its zero position. For a revolute or continuous joint, the axis gives the direction around which it rotates. For a prismatic joint, the axis gives the direction in which the child slides. A fixed joint defines a constant transform. Translations below are in metres and angle limits are in radians.

## Chassis and wheels

| Joint | Parent → child | Origin | Motion |
| --- | --- | --- | --- |
| `left_front_joint` | `base_link` → `left_front` | (0.115, 0.160, 0.065) | Continuous about +Y |
| `left_rear_joint` | `base_link` → `left_rear` | (−0.115, 0.160, 0.065) | Continuous about +Y |
| `right_front_joint` | `base_link` → `right_front` | (0.115, −0.160, 0.065) | Continuous about +Y |
| `right_rear_joint` | `base_link` → `right_rear` | (−0.115, −0.160, 0.065) | Continuous about +Y |

The front and rear wheels on each side share a velocity command. Equal left and right speeds drive the robot forward. A difference in side speeds turns the base. The controller uses a 0.065 m wheel radius and a 0.320 m separation between the left and right wheel centers. For commanded forward speed v and yaw rate ω, the ideal side speeds are v − ω × 0.160 and v + ω × 0.160. Dividing each by the wheel radius gives angular speed. The friction settings and contact solver determine actual motion in Gazebo, particularly during turns.

## Arm and gripper

| Joint | Parent → child | Origin | Motion and purpose |
| --- | --- | --- | --- |
| `mount_joint` | `base_link` → `arm_mount` | (0.105, 0, 0.111) | Fixed connection that carries the arm above the deck |
| `yaw_joint` | `arm_mount` → `turret` | (0, 0, 0.130) | Revolute about +Z, −1.40 to 1.40. Faces the tool toward the target. |
| `shoulder_joint` | `turret` → `upper_arm` | (0, 0, 0.035) | Revolute about +Y, −1.80 to 1.40. Raises or lowers the first arm link. |
| `elbow_joint` | `upper_arm` → `forearm` | (0.180, 0, 0) | Revolute about +Y, −0.10 to 2.65. Changes reach and lets the arm fold. |
| `wrist_joint` | `forearm` → `palm` | (0.160, 0, 0) | Revolute about +Y, −2.25 to 1.50. Adjusts palm pitch. |
| `left_finger_joint` | `palm` → `left_finger` | (0.030, 0.055, 0) | Slides along −Y from 0 to 0.040 m |
| `right_finger_joint` | `palm` → `right_finger` | (0.030, −0.055, 0) | Slides along +Y from 0 to 0.040 m |

The yaw joint points the arm in the horizontal plane. Shoulder and elbow angles jointly position the wrist within that plane's vertical section. The wrist cancels the combined shoulder and elbow pitch for a level palm. The target calculation uses the two arm lengths and an offset from the wrist to the grip center. Each finger has its own joint and the mission sends equal inward positions so the fingers close symmetrically. The cube is held through simulated contact while the arm raises it. After release, the tool retracts to clear the stand.

The [SRDF](../src/mobile_manipulator_demo/config/robot.srdf) groups the four revolute joints for MoveIt. It keeps a folded travel configuration and lists specific adjacent robot links that touch by design. Gazebo still uses collision geometry to simulate physical contact.

## Fixed sensor connections

| Joint | Parent → child | Mount transform | Role |
| --- | --- | --- | --- |
| `laser_mount` | `base_link` → `laser_link` | (−0.080, 0, 0.158) | Holds range scans in a known frame for localization and costmaps |
| `camera_mount` | `base_link` → `camera_link` | (0.180, −0.085, 0.250), pitch 0.31 | Holds the RGB-D camera facing the pickup area |
| `camera_optical_joint` | `camera_link` → `camera_optical` | Zero translation, roll and yaw approximately −π/2 | Converts the camera link convention to the optical convention |
| `imu_mount` | `base_link` → `imu_link` | (0, 0, 0.100) | Defines where inertial messages are expressed |

The camera optical frame uses Z forward. The detector uses depth and camera calibration to obtain a point in that frame, then TF expresses the point in `base_link`. This conversion accounts for the camera offset and pitch. The LiDAR frame and base transforms let AMCL compare scans against the room map.

## How commands reach the joints

[controllers.yaml](../src/mobile_manipulator_demo/config/controllers.yaml) maps the drive controller to the four wheel velocity interfaces, the arm trajectory controller to four position interfaces, and the hand trajectory controller to the two finger position interfaces. The joint-state broadcaster reports the current positions and velocities. Robot state publisher combines those positions with the URDF tree to publish link transforms. Gazebo ros2_control applies the commands to the simulated mechanisms. See [ROS interfaces](ROS_INTERFACES.md) for action names and inspection commands.
