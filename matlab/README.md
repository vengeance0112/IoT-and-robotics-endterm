# MATLAB arm checks and debugging

MATLAB is an offline geometry check for the mobile manipulator. We ran [arm_walkthrough.m](arm_walkthrough.m) in MATLAB R2026b Update 3. The script solved three arm positions, reconstructed their tool-tip coordinates and exported a plot. The [MATLAB run log](../evidence/matlab-test.log) records the angles and the passing assertions.

![Three arm poses plotted in MATLAB](../evidence/matlab-arm-poses.png)

## How to run it

1. Open MATLAB and make this repository's `matlab` directory the current folder.
2. Enter `arm_walkthrough` in the Command Window.
3. Look for the Ready, Grip and Lift panels and their four joint angles in the console.

The script uses base MATLAB. You can save the plot from the same session after running it:

```matlab
arm_walkthrough
exportgraphics(gcf, 'arm-poses.png', 'Resolution', 180)
```

## Geometry used by the script

| Input | Value | Meaning |
| --- | --- | --- |
| Shoulder pivot | (0.105, 0, 0.276) m | Pivot position in the base frame |
| Upper arm length | 0.180 m | Distance from shoulder to elbow |
| Forearm length | 0.160 m | Distance from elbow to wrist |
| Grip offset | 0.073 m | Nominal horizontal distance from the wrist to the grip center |
| Palm pitch | 0 rad | The wrist offsets shoulder and elbow pitch so the palm stays level |

The target uses metres in the robot base frame with X forward, Y sideways and Z upward. The arm model uses radians for calculation and displays the joint angles in degrees. The four calculated angles are yaw, shoulder, elbow and wrist. The finger positions are handled separately by ROS.

## How each pose is checked

1. **Find the direction.** Subtract the shoulder position from the target and use the horizontal displacement to calculate yaw.
2. **Find the wrist target.** Subtract the grip offset along the approach direction. The two arm links must reach this wrist point while the palm stays horizontal.
3. **Check reach.** Use the link lengths and the law of cosines to calculate the elbow cosine. If it falls outside −1 to +1, the target cannot be solved by this geometric model.
4. **Calculate the other angles.** The shoulder angle follows from the height difference and the two-link triangle. The wrist angle is the negative sum of shoulder and elbow pitch, giving a level palm.
5. **Reconstruct the tip.** Starting at the shoulder, advance along the upper arm, then the forearm, then the horizontal grip offset. Compare the resulting XYZ point to the requested target.
6. **Check the result.** The script requires the Euclidean distance between the target and reconstructed tip to be under 1e-8 m. This is a numerical consistency tolerance for an ideal model.

## Recorded results

Joint angles are rounded as printed by MATLAB. They are illustrative model poses, with targets chosen ahead of the base.

| Pose | Requested XYZ in m | Yaw | Shoulder | Elbow | Wrist | Interpretation |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Ready | (0.400, 0, 0.200) | 0° | −24.0° | 92.9° | −68.9° | Arm positioned above the pickup area |
| Grip | (0.460, 0, 0.145) | 0° | 2.51° | 47.8° | −50.3° | Tool lowered to the nominal grasp height |
| Lift | (0.430, 0, 0.260) | 0° | −35.5° | 84.3° | −48.8° | Tool raised into a higher carry position |

The red dot shows the requested target and the blue segments show the model arm. The plotted axes are forward distance and height. The three recorded cases have zero lateral offset.

## How the check helps diagnose geometry errors

| Symptom | What to inspect in MATLAB | What it tells you |
| --- | --- | --- |
| Target is outside reach | Check the target units, shoulder offset, link lengths and wrist-to-grip offset. | The planar two-link triangle cannot close for that point and palm orientation. Moving the base nearer changes that geometry. |
| Target looks reachable but the tip assertion fails | Inspect the sign of the vertical displacement, the angle units and the cumulative shoulder-plus-elbow angle. | The inverse and forward calculations disagree. The failing assertion makes this visible before a Gazebo run. |
| Palm pitches during visualization | Check that shoulder + elbow + wrist sums to zero within numerical precision. | The wrist must compensate for the other two pitch joints. |
| MATLAB passes but MoveIt rejects a live target | Check the live joint limits, state and collision messages in MoveIt. | The simplified MATLAB model only checks geometry and the reconstructed point. |
| Gazebo closes the fingers and the cube stays on the stand | Read the cube pose at lift, the grasp attempt and the controller results. | This is a contact or execution problem. The numerical MATLAB pose check does not simulate the gripper or cube. |

The project logs showed an out-of-reach camera estimate on an earlier Gazebo run. The deployed fix was camera-guided base alignment in ROS before arm motion. MATLAB supplied a separate way to check that the nominal arm geometry and angle signs were consistent. The later changes to finger closure, settling time, lift speed and grasp retry behavior were evaluated in Gazebo. See the [debugging guide](../docs/VERIFICATION_AND_DEBUGGING.md) and the [final three-run report](../docs/GRASP_VERIFICATION.md).

For changes to link lengths, first update the robot description and the arm calculations, then rerun MATLAB with the same geometry. Afterward, repeat the ROS and Gazebo mission checks to cover frames, collisions, sensor feedback, friction and object motion.
