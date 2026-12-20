#!/usr/bin/env bash
set -e
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
if [[ ! -f install/local_setup.bash ]]; then
    ./build.sh
fi
if [[ -z "${GZ_PARTITION:-}" || "$GZ_PARTITION" == stet302_student_lab ||
      "$GZ_PARTITION" == stet302-native-* ]]; then
    export GZ_PARTITION="stet302-native-$$-$RANDOM"
    printf '%s\n' "$GZ_PARTITION" > install/.gazebo-partition
fi
source env.sh
# Frame the X and both platforms once the Gazebo window is ready.
if [[ " $* " != *" gui:=false "* ]]; then
    (
        for attempt in {1..8}; do
            if gz service -s /gui/move_to/pose --reqtype gz.msgs.GUICamera --reptype gz.msgs.Boolean --timeout 2000 --req 'pose: {position:{x:-1.64 y:0 z:3.35} orientation:{y:0.5299 w:0.8480}}' | grep -q "data: true"; then
                break
            fi
            sleep 1
        done
    ) > /dev/null 2>&1 &
fi
exec ros2 launch mobile_manipulator_demo demo.launch.py "$@"
