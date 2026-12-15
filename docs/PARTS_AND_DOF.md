# Parts and degrees of freedom

This is the component reference for the simulated robot. A degree of freedom (DOF) is one independent direction of motion at a joint. A rotating joint has one angular DOF. A sliding joint has one linear DOF. A fixed connection has zero DOF. Dimensions and masses below are values from the simulation, in millimetres and grams for convenient comparison. Box dimensions are length × width × height along the link's X, Y and Z axes.

## DOF count

| Subassembly | Movable joints in the model | Joint DOF | How it is commanded |
| --- | ---: | ---: | --- |
| Drive | Four continuous wheel joints | 4 | Two side speeds. The two left wheels receive the left-side command, and the two right wheels receive the right-side command. |
| Arm | Yaw, shoulder, elbow and wrist | 4 | Four joint angles in a MoveIt arm trajectory. |
| Gripper | Two prismatic finger joints | 2 | One symmetric open or close operation sends a position to each finger. |
| Chassis, arm mount and sensor mounts | Fixed connections | 0 | Move with their parent links. |
| **Total modeled movable joints** | **10** | **10** | The controller groups wheel and finger commands as described above. |

The base can change its X position, Y position and heading on the floor. Its drive commands are forward speed and turn rate. It reaches sideways positions by turning and driving. That floor motion is separate from the count of ten movable joints in the robot description. The standalone red cube is also separate.

## Chassis and drivetrain

| Part | Quantity | Size | Modeled mass | Motion and role |
| --- | ---: | --- | ---: | --- |
| Chassis | 1 | 370 × 280 × 70 mm | 3,000 g | Main support for the wheels, arm and sensors. Its geometry center is 76 mm above the base origin. |
| Arm mount | 1 | 80 × 100 × 130 mm | 400 g | Fixed to the chassis. Raises the arm and supports the rotating turret. Its origin is 105 mm forward and 111 mm above the base origin. |
| Left front wheel | 1 | 130 mm diameter × 35 mm wide | 180 g | Rotates about Y. Center at (115, 160, 65) mm relative to the base. |
| Left rear wheel | 1 | 130 mm diameter × 35 mm wide | 180 g | Rotates about Y. Center at (−115, 160, 65) mm. |
| Right front wheel | 1 | 130 mm diameter × 35 mm wide | 180 g | Rotates about Y. Center at (115, −160, 65) mm. |
| Right rear wheel | 1 | 130 mm diameter × 35 mm wide | 180 g | Rotates about Y. Center at (−115, −160, 65) mm. |

The wheelbase is 230 mm between the front and rear axle centers. The track is 320 mm between the left and right wheel centers. The differential-drive controller uses the 65 mm radius and 320 mm track to convert base motion commands into wheel speeds. Side speeds in the same direction drive the robot forward or backward. A difference between side speeds turns it.

## Arm and finger parts

| Part | Size | Modeled mass | Joint and working range | Role |
| --- | --- | ---: | --- | --- |
| Turret | 55 × 55 × 35 mm | 140 g | Yaw about Z, −1.40 to +1.40 rad | Aims the arm left or right around the upright. |
| Upper arm | 180 × 34 × 34 mm | 190 g | Shoulder pitch about Y, −1.80 to +1.40 rad | First reach segment, 180 mm from shoulder to elbow. |
| Forearm | 160 × 30 × 30 mm | 140 g | Elbow pitch about Y, −0.10 to +2.65 rad | Second reach segment, 160 mm from elbow to wrist. |
| Palm | 32 × 125 × 32 mm | 100 g | Wrist pitch about Y, −2.25 to +1.50 rad | Holds both fingers. The wrist can counter the shoulder and elbow pitch to keep the palm level. |
| Left finger | 96 × 12 × 38 mm | 55 g | One linear DOF along −Y, 0 to 40 mm travel | Moves toward the cube from the left side. |
| Right finger | 96 × 12 × 38 mm | 55 g | One linear DOF along +Y, 0 to 40 mm travel | Moves toward the cube from the right side. |

The shoulder is 276 mm above the base origin. The nominal wrist-to-grip-center offset used for kinematics is 73 mm. The open inside gap between the fingers is 98 mm, based on the 110 mm spacing between their centers and the 12 mm finger thickness. The cube is 50 mm wide, so the fingers can enter from its sides and close around it. The arm joints use a modeled effort limit of 18 N·m and velocity limit of 2 rad/s per joint. The finger joints use 15 N and 0.1 m/s per joint. These limits are simulation settings.

## Fixed sensors

| Part | Housing size | Modeled mass | Mount position relative to base | What it measures |
| --- | --- | ---: | --- | --- |
| LiDAR | 65 × 65 × 35 mm | 90 g | (−80, 0, 158) mm | 360 horizontal ranges per scan at 10 Hz over 360°. Range is 0.08 to 8 m. |
| RGB-D camera | 34 × 65 × 31 mm | 70 g | (180, −85, 250) mm, with 0.31 rad pitch | 320 × 240 color and depth at 8 Hz. The horizontal field of view is 1.2 rad and the clipping range is 0.05 to 5 m. |
| Camera optical frame | Coordinate frame | No separate mass | At the camera link origin, rotated into the optical convention | Makes depth the forward Z axis for 3D projection. |
| IMU | Sensor on a frame-only link | No separate mass | (0, 0, 100) mm | Publishes inertial data at 25 Hz. |

Each sensor has zero articulated DOF. It follows the base through its fixed mount. A sensor's measurement axes describe what it reads. They do not increase the robot's joint count. The LiDAR serves localization and navigation. The RGB-D camera serves target detection and alignment before grasping.

## Mission objects and fixtures

| Part | Size | Modeled mass or type | Role |
| --- | --- | --- | --- |
| Red cube | 50 × 50 × 50 mm | 23 g, dynamic body | Payload that can move under gravity and gripper contact. |
| Yellow stand | 290 × 360 × 115 mm | Static | Holds the cube at pickup height. |
| Green stand | 320 × 400 × 115 mm | Static | Provides the landing area for delivery. |
| Obstacle | 500 × 550 × 540 mm | Static | Adds an occupied region for navigation. |
| Floor | 5,300 × 4,300 × 100 mm | Static | Supports the robot and fixtures. |
| North and south walls | 5,150 × 150 × 540 mm each | Static | Define the long sides of the room. |
| East and west walls | 150 × 4,000 × 540 mm each | Static | Close both ends of the room. |
| Blue X | Two strokes, 840 × 85 × 2 mm each | Visual marker | Identifies the start and return point. |

The robot has 4,960 g of explicitly modeled mass excluding the payload. For exact model entries, see the [robot Xacro](../src/mobile_manipulator_demo/description/robot.urdf.xacro), [sensor Xacro](../src/mobile_manipulator_demo/description/gazebo.xacro) and [room SDF](../src/mobile_manipulator_demo/worlds/lab.sdf). The [connections guide](JOINTS_AND_CONNECTIONS.md) maps each part to its parent and controller.
