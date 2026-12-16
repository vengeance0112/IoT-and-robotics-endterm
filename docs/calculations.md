# Calculations and theory

This guide follows the mission from map geometry and camera measurements to wheel commands, arm angles, grasp checks and final test results. Dimensions and masses are simulation inputs. The three historical trial results, recorded before the obstacle moved into the pickup lane, come from Gazebo measurements. Worked examples identified as illustrations use chosen values to explain a formula.

Use SI units in calculations. Convert metres to centimetres by multiplying by 100. Convert radians to degrees by multiplying by 180/π. In the robot base frame, +X points forward, +Y points left and +Z points up.

- [Room, map and navigation](#room-map-and-navigation)
- [Wheels and differential drive](#wheels-and-differential-drive)
- [RGB-D and target alignment](#rgb-d-and-target-alignment)
- [Arm inverse and forward kinematics](#arm-inverse-and-forward-kinematics)
- [Gripper, contact and physical checks](#gripper-contact-and-physical-checks)
- [Mass and inertia](#mass-and-inertia)
- [Measured results and timing](#measured-results-and-timing)

## Room, map and navigation

### Distance between stations

The yellow stand center is (1.85, −1.22) m. The green stand center is (−1.85, 1.22) m. The horizontal separation is the length of the diagonal formed by the two coordinate changes:

```text
Δx = −1.85 − 1.85 = −3.70 m
Δy =  1.22 − (−1.22) = 2.44 m
distance = sqrt(Δx² + Δy²) = sqrt(13.69 + 5.9536) = 4.432 m
```

The base stops short of each stand so the arm can reach the platform with clearance for the chassis. The pickup goal is (1.345, −1.22) m, 0.505 m from the yellow stand center. The drop-off goal is (−1.36, 1.22) m, 0.490 m from the green stand center. The drop-off goal has yaw π, so the robot faces the stand to its west. The blue X is at (−1.45, −1.22) m. These are goal and model coordinates. The recorded travel path also includes turning, alignment and obstacle-aware motion. [Mission constants](../src/mobile_manipulator_demo/mobile_manipulator_demo/mission.py)

### Map grid

The map has 224 columns and 184 rows. Each cell covers 0.025 m × 0.025 m. This gives a grid extent of 5.60 m × 4.60 m, including the area around the room. The map origin is (−2.8, −2.3) m. For points inside the map, use:

```text
grid_x = floor((world_x − origin_x) / resolution)
grid_y = floor((world_y − origin_y) / resolution)
```

For the blue X, that gives (54, 43), using zero-based indices from the lower-left world origin. To inspect the PGM image, convert the grid row to the image row with `image_row = 183 − grid_y`. PGM rows run down from the top. The map defines occupancy thresholds of 0.65 for occupied cells and 0.25 for free cells. Nav2 uses costmap layers to mark obstacles and place travel costs around them. [Map metadata](../src/mobile_manipulator_demo/config/lab.yaml) · [Nav2 settings](../src/mobile_manipulator_demo/config/nav2.yaml)

### Heading and localization

For a planar yaw angle ψ, the mission represents orientation as a quaternion with x = 0, y = 0, z = sin(ψ/2) and w = cos(ψ/2). A yaw of π therefore gives approximately (0, 0, 1, 0). Quaternions are how the ROS goal message carries orientation.

AMCL estimates pose by predicting movement from the odometry transform and comparing LiDAR scans with the map. Here the odometry transform comes from Gazebo. The Navigator tracks whether the robot meets its configured goal tolerance, which is 0.065 m in position and 0.085 rad, or about 4.87°, in heading. The project reports simulator-measured final positions separately from this estimated goal check. [Navigation configuration](../src/mobile_manipulator_demo/config/nav2.yaml)

## Wheels and differential drive

The wheels have radius r = 0.065 m, a track B = 0.320 m between left and right wheel centers, and a 0.230 m front-to-rear wheelbase. The four-wheel controller assigns one side speed to both wheels on the left and one to both wheels on the right. For an ideal differential drive:

```text
v_left  = v − ω × B/2
v_right = v + ω × B/2
wheel angular speeds = v_left/r and v_right/r
v = (v_right + v_left)/2
ω = (v_right − v_left)/B
```

Here v is forward speed in m/s and ω is yaw rate in rad/s. At an illustrative straight command of 0.23 m/s, both sides turn at 0.23 / 0.065 = 3.54 rad/s, or about 33.8 rpm. With a pure turn at 0.65 rad/s, the ideal side speeds are −0.104 and +0.104 m/s, so the wheel speeds are −1.60 and +1.60 rad/s. The turning radius for combined translation and rotation is v/ω when ω is nonzero. Real simulated motion can differ from these ideal values because the four wheels scrub sideways during turns. The chassis uses simulated ground contact and the demo uses Gazebo odometry for the navigation transform. [Wheel controller settings](../src/mobile_manipulator_demo/config/controllers.yaml)

A simple odometry illustration uses small changes in wheel angle. Multiply each side's angular increment by r to get the side travel, average those distances for forward displacement, and divide their difference by B for heading change. In this project's Nav2 configuration, the Gazebo odometry transform supplies the motion estimate used by localization.

## RGB-D and target alignment

### From image and depth to metres

The simulated camera produces 320 × 240 images at 8 Hz. This is a nominal interval of 0.125 s per frame. The detector rejects color and depth pairs with timestamps more than 0.13 s apart. It finds the largest contour in two HSV red ranges, (0, 120, 65) to (10, 255, 255) and (170, 120, 65) to (179, 255, 255), because red wraps around the ends of OpenCV's hue scale. The contour must cover at least 35 pixels². The code shrinks the mask using a 3 × 3 kernel to reduce contributions from the contour edge. It requires at least 12 finite depth samples between 0.08 and 2.0 m. It uses the median depth and median pixel coordinates because a few extreme values have less influence on the median.

For the pinhole camera model, let (u, v) be that image point and d be its depth. The calibrated focal lengths are fx and fy in pixels. The principal point (cx, cy) is the optical center in image coordinates.

```text
Xopt = (u − cx) × d / fx
Yopt = (v − cy) × d / fy
Zopt = d
```

Illustration with a chosen calibration. With (u, v) = (180, 122), (cx, cy) = (160, 120), fx = fy = 240 pixels, and d = 0.30 m, the optical point is (0.025, 0.0025, 0.30) m. The code uses incoming camera calibration rather than those illustrative numbers.

The camera has a 1.2 rad horizontal field of view. An ideal centered 320-pixel pinhole camera at that field of view would give fx = 160 / tan(0.6) ≈ 234 pixels, which gives the scale of the projection. TF then applies rotation and translation to move the optical point into the robot base frame. In matrix notation, p_base = R × p_opt + t. The detector adds 0.021 m to the base-frame X estimate as an empirical correction from the observed face toward the cube center. [Detector and thresholds](../src/mobile_manipulator_demo/mobile_manipulator_demo/perception.py) · [Camera model](../src/mobile_manipulator_demo/description/gazebo.xacro)

### From target position to base alignment

During pickup alignment, the mission calculates the heading error as atan2(y, x), where x and y are the detected cube coordinates in the base frame. For (0.44, 0.02) m, the error is about 0.0454 rad or 2.60°. The angular command uses 1.6 times that angle with a limit of ±0.24 rad/s. When the angle is within 0.012 rad and the cube is farther than 0.438 m ahead, the base uses a forward command of 0.8 × (x − 0.429), capped at 0.060 m/s. The mission looks for three stable observations, then stops before moving the arm. [Alignment implementation](../src/mobile_manipulator_demo/mobile_manipulator_demo/mission.py)

## Arm inverse and forward kinematics

### Inverse kinematics

Inverse kinematics calculates joint angles from a target position. The arm model has a shoulder pivot at (0.105, 0, 0.276) m, an upper arm length a = 0.180 m, a forearm length b = 0.160 m, and a level-palm grip offset g = 0.073 m. For a desired grip point (x, y, z), first point the turret toward the target, then solve a two-link triangle:

```text
dx = x − 0.105
yaw = atan2(y, dx)
reach = sqrt(dx² + y²) − g
down = 0.276 − z
d = sqrt(reach² + down²)
c = (d² − a² − b²) / (2ab)
elbow = acos(c)
shoulder = atan2(down, reach) − atan2(b sin(elbow), a + b cos(elbow))
wrist = −shoulder − elbow
```

The law of cosines gives c. If c falls outside [−1, 1], the wrist target lies outside the ideal two-link reach for this geometry. The triangle inequality gives `|a − b| ≤ d ≤ a + b`, or 0.020 to 0.340 m, before joint limits and collision checks. The mission uses one elbow solution. MoveIt handles joint limits, collisions and trajectory planning in the configured arm group. The wrist angle cancels the combined shoulder and elbow pitch for a level palm.

### Worked Grip pose and forward check

For the recorded MATLAB Grip target (0.460, 0, 0.145) m, the yaw is zero. The planar reach is 0.460 − 0.105 − 0.073 = 0.282 m. The vertical drop is 0.276 − 0.145 = 0.131 m. The shoulder-to-wrist distance is about 0.311 m and c is about 0.672. The script gives approximately **yaw 0°, shoulder 2.51°, elbow 47.8°, wrist −50.3°**.

Forward kinematics starts with the angles and reconstructs the position. Define the horizontal unit vector e = (cos yaw, sin yaw, 0) and the upward vector k = (0, 0, 1). For angles θs and θe:

```text
elbow point = shoulder pivot + a × (cos(θs)e − sin(θs)k)
wrist point = elbow point + b × (cos(θs + θe)e − sin(θs + θe)k)
grip point = wrist point + g × e
error = Euclidean distance between the reconstructed grip and XYZ target
```

Using the unrounded angles, MATLAB checks that the error is below 1e-8 m. The Ready, Grip and Lift targets all passed. This tolerance measures mathematical consistency in the ideal arm model. The physical drop and return accuracies in Gazebo are measured in centimetres. [MATLAB explanation and angle table](../matlab/README.md) · [Recorded MATLAB output](../evidence/matlab-test.log)

## Gripper, contact and physical checks

### Finger opening and load

At zero closure, the finger centers are 0.110 m apart and each finger is 0.012 m thick across the closing direction. The open inside gap is 0.098 m. This gives an ideal clearance of (0.098 − 0.050)/2 = 0.024 m per side for the 0.050 m cube when centered. For symmetric travel s, the nominal gap decreases by 2s. Contact with a centered cube begins at approximately 0.024 m travel per finger. The mission commands 0.039 m per finger, within the 0.040 m joint limit. The resulting squeeze depends on simulated contact and controller response.

Under an **illustrative** static model with two symmetric contacts, the total upward friction available is 2μN, where N is the normal force on each side and μ is a contact friction coefficient. The payload weight is 0.023 × 9.81 ≈ 0.226 N under standard gravity. A vertical lift needs upward contact force to support that weight, with extra margin during acceleration. The actual contact forces were not used to score the trials. Finger alignment and physical cube pose were used for verification. [Finger geometry and limits](../src/mobile_manipulator_demo/description/robot.urdf.xacro)

### Lift, transport and placement thresholds

The nominal resting cube center is at 0.115 + 0.050/2 = 0.140 m above the floor. The code uses the observed starting cube height. The lift passes when current height exceeds that reading by 0.065 m. A reported lift to 0.239 m is approximately 0.099 m above nominal resting height. The mission waits 0.8 s of simulation time after closing before commanding the lift and can realign and retry if the lift check fails.

On reaching green, the payload must still be more than 0.060 m above the initial height and within 0.16 m horizontally of the stand center. After release, the mission requires:

```text
0.124 m < cube center height < 0.172 m
|cube x − green stand center x| < 0.13 m
|cube y − green stand center y| < 0.15 m
```

For example, a centered, axis-aligned 0.050 m cube could fit on the 0.320 × 0.400 m top with its center up to 0.135 m away in X and 0.175 m in Y. The mission uses tighter position bands for its acceptance check. Cube rotation can change the outer footprint. The test result uses the settled cube position from Gazebo. [Mission verification logic](../src/mobile_manipulator_demo/mobile_manipulator_demo/mission.py)

## Mass and inertia

The sum of explicitly assigned robot link masses is:

```text
3.000 + 0.400 + 4(0.180) + 0.140 + 0.190 + 0.140
+ 0.100 + 2(0.055) + 0.090 + 0.070 = 4.960 kg
robot plus 0.023 kg cube = 4.983 kg
```

Mass measures resistance to linear acceleration. Weight is the force mg. Moment of inertia measures resistance to angular acceleration. For a uniform rectangular box with side lengths sx, sy and sz and mass m, the corresponding **center-of-mass** diagonal inertias are:

```text
Ixx = m × (sy² + sz²) / 12
Iyy = m × (sx² + sz²) / 12
Izz = m × (sx² + sy²) / 12
```

For the 3.000 kg chassis with sides 0.370, 0.280 and 0.070 m, the diagonal values are about (0.020825, 0.035450, 0.053825) kg·m². The Xacro puts the inertial origin at the box center. Wheel inertias are set explicitly in the model. These values describe the simulated links. [Robot inertial definitions](../src/mobile_manipulator_demo/description/robot.urdf.xacro)

## Obstacle footprint and detour

The box center is (−0.150, −1.220) m and its footprint measures 0.500 × 0.550 m. Subtract and add half the width and depth to get X bounds from −0.400 to 0.100 m and Y bounds from −1.495 to −0.945 m. Home and the pickup base goal lie at Y = −1.220 m, so their straight segment intersects the box. Its length is 1.345 − (−1.450) = 2.795 m. The occupancy grid uses 0.025 m cells and the live laser updates the costmaps. Add the distances between consecutive plan samples to measure the detour. The recorded Run 2 plan was about 3.19 m. [Current obstacle verification](OBSTACLE_VERIFICATION.md)

## Historical grasp results and timing

### Drop-off and return errors

For the horizontal error, subtract the reference X and Y from the measured X and Y, square both differences, sum and take the square root. For trial 1, Gazebo measured the cube at (−1.750664, 1.258458) m and the final robot base at (−1.462310, −1.263904) m.

```text
Drop-off = sqrt((−1.750664 − (−1.85))² + (1.258458 − 1.22)²)
         ≈ 0.1065 m ≈ 10.7 cm
Return   = sqrt((−1.462310 − (−1.45))² + (−1.263904 − (−1.22))²)
         ≈ 0.0456 m ≈ 4.6 cm
```

The visible X and station center are reference coordinates. The terminal's return message uses the estimated base pose in the map frame. The verification report uses the recorded simulated positions. [Trial 1 cube pose](../evidence/repeatability/F-1-cube.txt) · [Trial 1 base pose](../evidence/repeatability/F-1-home.txt)

### Elapsed wall time and repeatability

Time is measured from the first mission log, `Waiting for localization`, to `MISSION COMPLETE`. Subtract the start timestamp from the end timestamp using the same log clock. For run 1:

```text
1797361478.354437552 − 1797361315.473296359
= 162.881141193 s
Rounded to the nearest second = 163 s = 2 min 43 s
```

The same subtraction yields a timestamp for pickup arrival, physical lift, arrival at green and verified release. These are wall-clock times, including initialization and any alignment. Simulation time separately controls sensor stamps and the gripper settling delay.

| Run | Lift height above floor | Drop-off error | Return error | Wall time | First-attempt pickup |
| --- | ---: | ---: | ---: | ---: | --- |
| 1 | 23.9 cm | 10.7 cm | 4.6 cm | 2:43 | Yes |
| 2 | 24.1 cm | 8.8 cm | 5.3 cm | 2:33 | Yes |
| 3 | 23.9 cm | 9.8 cm | 2.6 cm | 2:38 | Yes |

For these three runs, the first-attempt pickup rate is 3/3 = 100%, and the full mission completion rate is also 3/3 = 100%. Using the rounded table values, the mean wall time is (163 + 153 + 158)/3 = 158 s, or 2:38. Mean drop-off error is about 9.8 cm, and mean return error is about 4.2 cm. These statistics describe the three recorded runs with the fixed room and cube. [Checkpoint table and raw logs](GRASP_VERIFICATION.md)
