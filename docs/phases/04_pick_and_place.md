# Phase 4. Manipulation

Base yaw points the arm toward the cube. The shoulder and elbow pitch angles come from a two-link triangle. The wrist balances the two pitch angles to stay level. MoveIt plans between the current and requested joint angles. A trajectory controller executes the result.

The gripper closes around the cube, the arm raises it, and the simulator's cube-pose feedback checks that the cube rose. After the drive to the delivery stand, the mission lowers the cube, opens the fingers and checks the dropped cube position.

## Final grasp sequence

1. Align the base from fresh RGB-D frames and stop.
2. Move the open gripper above the target and descend with the palm level.
3. Close the fingers and allow contact to settle before lifting.
4. Verify the cube rose in Gazebo. If it stays on the stand, open the fingers, clear the camera view and realign before trying again.
5. Carry the cube directly to the green stand, lower it, release it, retract and confirm the cube is resting within the stand area.

```mermaid
flowchart LR
    A["Center from RGB-D"] --> B["Descend with fingers open"]
    B --> C["Close and settle"]
    C --> D["Lift and measure"]
    D -->|Lift confirmed| E["Carry toward green stand"]
    D -->|Retry available| A
```

The final three trials all lifted on the first attempt. See [the verification report](../GRASP_VERIFICATION.md) for measured results.

## What counts as successful contact

The gripper approaches with the fingers open and the palm level. Closing presses the faces of the fingers against the cube. The longer contact area, brief settling period and slower lift reduce the chance of slip. MoveIt reporting that an arm trajectory finished only confirms the arm motion. The independent cube-pose check confirms whether the cube actually rose. At delivery, the controller checks the cube position again after retracting the arm.
