#!/usr/bin/env bash
set -e
cd /workspace
source env.sh

# Start a virtual display if the container runs without a desktop.
# The camera and laser still need server-side rendering.
if [[ -z "${DISPLAY:-}" ]]; then
    exec xvfb-run -a -s "-screen 0 1024x768x24" ./run_demo.sh gui:=false rviz:=false "$@"
fi
if [[ $# == 0 ]]; then
    set -- rviz:=true
fi
exec ./run_demo.sh "$@"
