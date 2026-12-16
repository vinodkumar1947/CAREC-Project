#!/usr/bin/env bash
# Run from the checkout root inside the CAREC development image.
set -eo pipefail
# ROS setup hooks can reference unset environment variables.
source /opt/ros/jazzy/setup.bash
set -u

echo "Checking the Dev Container user and home"
if [[ $(id -un) != carec || $(id -u) == 0 || ! -w "$HOME" ]]; then
  echo "Expected non-root carec with writable HOME, got $(id) and HOME=$HOME" >&2
  exit 1
fi
./scripts/bootstrap.sh --check

echo "Checking ROS 2 Jazzy, colcon and required packages"
if [[ ${ROS_DISTRO:-} != jazzy ]]; then
  echo "Expected ROS_DISTRO=jazzy, got ${ROS_DISTRO:-unset}" >&2
  exit 1
fi
ros2 --help >/dev/null
colcon list --help >/dev/null
for package in nav2_bringup slam_toolbox ros_gz_bridge ros_gz_sim; do
  echo "Locating $package"
  ros2 pkg prefix "$package"
done

echo "Starting a local ROS node without external discovery"
ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST timeout -k 5s 20s python3 - <<'PY'
import rclpy

rclpy.init()
try:
    node = rclpy.create_node("carec_ci_smoke")
    print(node.get_fully_qualified_name())
    node.destroy_node()
finally:
    rclpy.shutdown()
PY

echo "Running ten Gazebo server iterations without a display"
work=$(mktemp -d)
trap 'rm -f "$work/smoke.sdf" "$work/gazebo.log"; rmdir "$work"' EXIT
cat > "$work/smoke.sdf" <<'SDF'
<sdf version="1.9">
  <world name="carec_ci">
    <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
  </world>
</sdf>
SDF
GZ_IP=127.0.0.1 timeout -k 5s 45s gz sim -s -r -v 2 --iterations 10 "$work/smoke.sdf" 2>&1 | tee "$work/gazebo.log"
# The CLI can return zero even when a system plugin failed to load.
if grep -Eq '\[Err\]|Failed to load system plugin' "$work/gazebo.log"; then
  echo "Gazebo reported a server error" >&2
  exit 1
fi
echo "Dev Container smoke test passed"
