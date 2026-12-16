# First-attempt grasp verification

Before the obstacle moved into the pickup lane, three sequential, freshly launched headless Gazebo missions with an isolated ROS domain and Gazebo partition for each run. Each mission started at the X and used one Nav2 goal from pickup to delivery.

| Trial | Physical lift | Drop-off error | Home error | Mission time |
| --- | --- | --- | --- | --- |
| 1 | 23.9 cm on attempt 1 | 10.7 cm | 4.6 cm | 2:43 |
| 2 | 24.1 cm on attempt 1 | 8.8 cm | 5.3 cm | 2:33 |
| 3 | 23.9 cm on attempt 1 | 9.8 cm | 2.6 cm | 2:38 |

Distances are measured from Gazebo ground truth to the station center and the blue X. Lift height is above the floor. Automatic retries are still enabled. Earlier tuning runs exercised that retry path.


## Mission checkpoints

Times below are wall-clock offsets from the first mission log in each trial. Each timestamp is rounded to the nearest second. Initialization, alignment, arm motion and return time contribute to the total.

| Run log | Pickup arrival | Physical lift | Drop-off arrival | Placement verified | Home confirmed |
| --- | ---: | ---: | ---: | ---: | ---: |
| [1](../evidence/repeatability/F-1.log) | 0:22 | 0:38 | 1:39 | 1:47 | 2:43 |
| [2](../evidence/repeatability/F-2.log) | 0:21 | 0:37 | 1:30 | 1:37 | 2:33 |
| [3](../evidence/repeatability/F-3.log) | 0:22 | 0:38 | 1:33 | 1:41 | 2:38 |

The placement distance is the horizontal distance between the final cube center and the green stand center. The return distance is the horizontal distance between the final Gazebo base pose and the blue X. Each is calculated as the square root of the sum of the squared X and Y offsets. The raw cube and robot pose files are stored next to the logs.
