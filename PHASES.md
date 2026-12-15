# Development phases

Start with the [architecture](docs/01_ARCHITECTURE.md) for the complete system flow and [setup](README.md#setup-on-a-new-machine) to prepare the workspace.

| Phase | Milestone |
| --- | --- |
| [1. Robot and world](docs/phases/01_robot_and_world.md) | Build the model and check the room and stations |
| [2. Control and sensors](docs/phases/02_control_and_sensors.md) | Connect the controllers and verify ROS topics |
| [3. Navigation and vision](docs/phases/03_navigation_and_vision.md) | Reach pickup, localize the cube and plan the route |
| [4. Pick and place](docs/phases/04_pick_and_place.md) | Align, grasp, lift, carry and release |
| [5. Integration](docs/phases/05_integration.md) | Run the complete mission and compare repeatability |
| [6. MATLAB](docs/phases/06_matlab.md) | Validate the three arm poses with forward kinematics |

The [group planner](docs/PROJECT_PLANNER.md) describes the proposed responsibilities. The [test report](docs/TEST_REPORT.md) preserves the test history.
