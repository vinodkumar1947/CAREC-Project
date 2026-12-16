# CAREC Roadmap

Status: Proposed

Owner: Project Maintainer

Last Updated: 2026-12-15

Related Issues: [Initial backlog](docs/09-project-management/initial-backlog.md)

Related ADRs: [Decision index](docs/11-decisions/README.md)

No completion percentages are assigned without evidence. Advancement requires documented exit criteria and safety review.

## Phase 0 — Reference Safety Foundation (current)

The current milestone focuses on simulation and software validation. The [Python reference model](autonomy_ws/carec_simulation/core.py) simulates motion and evaluates commands. The [project scorecard](docs/status/PROJECT_SCORECARD.md) tracks earned progress and baseline scenarios. The [unit tests](tests/unit/test_reference_simulation.py) run without wheelchair hardware.

Phases 6–8 retain hardware, electronics, embedded firmware and physical integration as future work. Progression requires engineering readiness, independent safety review and maintainer approval. Mobile and cloud work may be proposed separately.

The first proposed integration milestone, [M0 — CAREC Simulation Foundation](docs/09-project-management/milestones.md), spans the foundation, digital wheelchair and manual simulation phases. To reach M0, a contributor must be able to launch the wheelchair in a clean environment, drive it, observe simulated sensors, trigger a stop and reproduce the results in CI. Autonomous navigation is a later Phase 4 goal.

## Phase 1 — Digital Wheelchair

Parameterized differential-drive model, motor behavior, encoders, IMU, simulated range sensors, and indoor world.

## Phase 2 — Manual Simulation

Joystick/keyboard input, teleoperation, velocity control, diagnostics, command timeout, and emergency stop.

## Phase 3 — Assisted Driving

Collision avoidance, speed assistance, doorway support, path correction, safety zones, and transparent intervention.

## Phase 4 — Autonomous Navigation

Mapping, SLAM, localization, Nav2 or approved alternative, goal navigation, dynamic avoidance, and recovery.

## Phase 5 — AI Perception

People and doorway detection, scene understanding, uncertainty, semantic navigation research, and diverse evaluation.

## Phase 6 — Hardware Prototype

Approved compute, sensors, motor interface, independent safety controller, power architecture, and unoccupied bench validation.

## Phase 7 — Hardware-in-the-Loop

Real controllers/sensors against simulated scenarios, timing, watchdog, fault, and interface evidence.

## Phase 8 — Controlled Wheelchair Testing

Owner-approved, unoccupied controlled testing followed only by separately authorized supervised user validation. Simulation results never substitute for these gates.

## Planning history

Earlier twelve-week planning is retained in git history and the [migration report](docs/documentation-migration-report.md); dates must be re-baselined by the maintainer.
