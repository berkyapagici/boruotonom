#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# ROS 2 Humble ortamini yukle
if [ -f /opt/ros/humble/setup.bash ]; then
    # shellcheck disable=SC1091
    source /opt/ros/humble/setup.bash
else
    echo "Hata: /opt/ros/humble/setup.bash bulunamadi." >&2
    exit 1
fi

exec ros2 launch "${SCRIPT_DIR}/simulation.launch.py" "$@"
