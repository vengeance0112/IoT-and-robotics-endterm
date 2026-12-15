# First-attempt grasp verification

Three sequential, freshly launched headless Gazebo missions with an isolated ROS domain and Gazebo partition for each run. Each mission started at the X and used one Nav2 goal from pickup to delivery.

| Trial | Physical lift | Drop-off error | Home error | Mission time |
| --- | --- | --- | --- | --- |
| 1 | 23.9 cm on attempt 1 | 10.7 cm | 4.6 cm | 2:43 |
| 2 | 24.1 cm on attempt 1 | 8.8 cm | 5.3 cm | 2:33 |
| 3 | 23.9 cm on attempt 1 | 9.8 cm | 2.6 cm | 2:38 |

Distances are measured from Gazebo ground truth to the station center and the blue X. Lift height is above the floor. Automatic retries are still enabled. Earlier tuning runs exercised that retry path.
