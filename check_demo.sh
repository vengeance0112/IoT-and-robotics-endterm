#!/usr/bin/env bash
set -eo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
source env.sh
tmp_robot=$(mktemp)
trap 'rm -f -- "$tmp_robot"' EXIT
xacro src/mobile_manipulator_demo/description/robot.urdf.xacro > "$tmp_robot"
check_urdf "$tmp_robot"
controllers=$(timeout 8 ros2 control list_controllers)
printf '%s\n' "$controllers"
for name in drive arm_controller hand_controller joint_state_broadcaster; do
    grep -E "^$name[[:space:]].* active" <<< "$(sed -E 's/\x1B\[[0-9;]*[mK]//g' <<< "$controllers")" > /dev/null
done
for topic in /clock /scan /rgbd/image /rgbd/depth_image /rgbd/camera_info /imu /drive/odom /joint_states; do
    printf '\n%s\n' "$topic"
    if [[ "$topic" == /clock ]]; then
        timeout 8 ros2 topic echo "$topic" --once
    else
        timeout 8 ros2 topic echo "$topic" --once --field header
    fi
done
timeout 8 ros2 lifecycle get /bt_navigator | grep active
ros2 action list | grep -E '(/move_action|/navigate_to_pose|/arm_controller/follow_joint_trajectory)'
