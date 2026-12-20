#!/usr/bin/env bash
# Isolate this exam project from other ROS and Gazebo workspaces.
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=73
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export FASTDDS_BUILTIN_TRANSPORTS=UDPv4
project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
if [[ -z "${GZ_PARTITION:-}" && -s "$project_dir/install/.gazebo-partition" ]]; then
    read -r GZ_PARTITION < "$project_dir/install/.gazebo-partition"
fi
export GZ_PARTITION="${GZ_PARTITION:-stet302_student_lab}"
if [[ -f "$project_dir/install/local_setup.bash" ]]; then
    source "$project_dir/install/local_setup.bash"
fi
