# CAREC Autonomy Workspace

The workspace contains the ROS 2 package scaffold for CAREC simulation. The [accepted ROS interface ADR](../docs/11-decisions/ADR-0009-stable-ros-interfaces.md) defines command ownership, health, and stop behavior.

## Build and verify

See the [architecture index](../docs/03-system-architecture/README.md) and [high-level architecture](../docs/03-system-architecture/high-level-architecture.md) for planned responsibilities.

## Contributor environment

Open the [development container](../docs/08-contributors/development-environment.md) and run `./scripts/bootstrap.sh --check` from the repository root. In a ROS 2 Jazzy shell with colcon installed, run

```bash
source /opt/ros/jazzy/setup.bash
cd autonomy_ws
colcon build --base-paths src
source install/setup.bash
ros2 launch carec_bringup workspace_smoke.launch.py
```

Expect the process to log `CAREC_WORKSPACE_SMOKE_OK` and exit. It exchanges a typed stop-intent message on a private test topic. Virtual wheelchair geometry, Gazebo worlds, and command handling are subsequent deliverables. See [workspace issue #20](https://github.com/vinodkumar1947/CAREC-Project/issues/20).

## Package boundaries

The scaffold contains interfaces, description, simulation, safety, evaluation and bringup packages. Perception, localization, navigation and shared control are planned.

```text
carec_interfaces      stable messages, services, actions, and reason codes
carec_description     wheelchair geometry, footprint, and drive profiles
carec_simulation      Gazebo adapters, sensors, worlds, and actors
carec_perception      sensor processing and uncertainty
carec_localization    pose estimation and health
carec_navigation      planning, control, and recovery
carec_shared_control  user-intent arbitration
carec_safety          command limits, watchdogs, collision monitoring, stop
carec_evaluation      scenarios, metrics, and evidence
carec_bringup         reproducible launch configurations
```

Dependencies must flow through reviewed interfaces. Navigation may propose motion; only `carec_safety` may publish to a simulator or future owner-controlled platform adapter.

## Hardware requirement

None. A physical wheelchair, embedded board, sensor, game controller, and GPU are not required for normal autonomy contributions.
