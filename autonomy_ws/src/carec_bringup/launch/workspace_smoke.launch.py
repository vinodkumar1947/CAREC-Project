"""Launch a bounded, headless ROS workspace probe."""

from launch import LaunchDescription
from launch.actions import RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch_ros.actions import Node


def generate_launch_description():
    probe = Node(package="carec_bringup", executable="workspace_smoke", output="screen")

    def confirm_probe_exit(event, _context):
        if event.returncode != 0:
            raise RuntimeError(f"CAREC workspace probe exited with code {event.returncode}")
        return []

    return LaunchDescription([
        RegisterEventHandler(OnProcessExit(target_action=probe, on_exit=confirm_probe_exit)),
        probe,
    ])
