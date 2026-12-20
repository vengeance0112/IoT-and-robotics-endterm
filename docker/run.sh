#!/usr/bin/env bash
set -euo pipefail

image=stet302-mobile-manipulator:jazzy
name=stet302-demo
options=(--rm --init --name "$name" --shm-size=512m -e "GZ_PARTITION=stet302-docker-$$-$RANDOM")

if ! docker image inspect "$image" >/dev/null 2>&1; then
    echo "Build the image first with: docker build -t $image ."
    exit 1
fi

if [[ "${1:-}" == "--headless" ]]; then
    shift
    exec docker run "${options[@]}" "$image" "$@"
fi

if [[ -z "${DISPLAY:-}" || ! -d /tmp/.X11-unix ]]; then
    echo "A Linux X11/XWayland display is required. Use --headless without a desktop."
    exit 1
fi

options+=(-e "DISPLAY=$DISPLAY" -v "$(readlink -f /tmp/.X11-unix):/tmp/.X11-unix:ro")

# Forward only the cookie for the current display, without changing xhost.
# FamilyWild permits the isolated container hostname to use the cookie.
cookie=""
if command -v xauth >/dev/null 2>&1; then
    cookie=$(mktemp)
    trap 'rm -f "$cookie"' EXIT
    xauth nlist "$DISPLAY" 2>/dev/null | sed 's/^..../ffff/' | xauth -f "$cookie" nmerge - >/dev/null 2>&1 || true
    if [[ -s "$cookie" ]]; then
        options+=(-e XAUTHORITY=/tmp/stet302.xauth -v "$cookie:/tmp/stet302.xauth:ro")
    fi
fi

# The GUI is optional, but opening both displays is the default presentation.
docker run "${options[@]}" "$image" rviz:=true "$@"
