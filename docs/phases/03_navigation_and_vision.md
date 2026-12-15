# Phase 3. Navigation and vision

AMCL compares the current laser scan with the room map to estimate pose. Nav2 plans a path and updates the command velocity until it reaches the goal. The estimated robot position connects map, odom and base frames.

HSV thresholding selects red pixels. A median depth measurement reduces the effect of invalid points and edge pixels. Camera calibration converts that pixel and depth to a 3D point. TF expresses that point relative to the robot. The arm compensates for the distance from the visible cube face to its center.

Follow the vision-only command in [the demo guide](../DEMO_GUIDE.md). Expect a navigation result and a 3D target in metres.

During pickup, the base uses fresh camera frames to center the cube and approach to about 44 cm. The controller stops before arm motion begins.

## Turning with four wheels

Turning caused slip. In trial 11, AMCL and the simulator disagreed about heading near the aisle. The final configuration uses Gazebo's OdometryPublisher for the odom to base_link transform, giving the simulator's measured motion to AMCL. This is an idealized simulation input. The drive controller still publishes wheel estimates on /drive/odom, with its duplicate TF disabled. Real hardware would need an estimate from encoders and sensors.

## Direct route

The blue X is home at (-1.45, -1.22) m. The yellow pickup platform is at (1.85, -1.22) m. The green platform is diagonally across the room at (-1.85, 1.22) m. Their centers are 4.43 m apart. Nav2 aims for a base pose within arm reach of each station. After lifting, the robot rotates toward delivery, crosses the room on a single goal and turns to face the green platform. Only after release does the base reverse for arm clearance.

## How the detector estimates a position

The RGB image identifies candidate red pixels. The depth image supplies the distance at the same location. Camera intrinsics specify how far each pixel lies from the camera principal point. The detector converts the pixel and depth to an optical-frame point and transforms it to the robot base before the mission uses it. A hidden cube or a missing depth value can prevent a usable estimate. This scene uses a known red payload rather than a general object classifier.
