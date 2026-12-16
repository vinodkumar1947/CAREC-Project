# Project Scorecard

**Status date:** 2026-12-15

**Current milestone:** Reference Safety Foundation

**Overall simulation-autonomy program:** 5% earned

This scorecard uses [project status](../../evaluation/status.json), [unit tests](../../tests/unit/) and [baseline scenarios](../../evaluation/scenarios/baseline.json). See the [roadmap](../../ROADMAP.md) for the proposed M0 integration milestone.

The existing firmware prototype is tracked separately because it does not satisfy the new simulation-autonomy milestones.

## Earned progress

| Deliverable | Weight | Earned | Evidence |
|---|---:|---:|---|
| Reproducible contributor setup | 10% | 3% | [WSL2 validation](https://github.com/vinodkumar1947/CAREC-Project/blob/adb1707fdb19e9002579969e24a825a820e26d1c/docs/07-testing/windows-wsl2-validation.md) recorded a successful container rebuild and 9 passing pytest cases. RViz display blocked. |
| Digital wheelchair and sensors | 15% | 0% | Python motion model available. Gazebo wheelchair, indoor world and simulated sensors pending. |
| Safety kernel | 20% | 1% | Python supervisor and fault tests available. ROS 2 integration pending. |
| Scenario and metrics framework | 15% | 1% | Six baseline scenarios defined. Unit regression configured in CI. Scenario metrics and reporting pending. |
| Shared control | 15% | 0% | Not implemented |
| Supervised navigation | 10% | 0% | Not implemented |
| Perception research | 5% | 0% | New benchmark not established |
| Hardware-in-the-loop validation | 5% | 0% | Deferred |
| Controlled physical validation | 5% | 0% | Deferred |

Counts cover Python tests only. One parameterized function can produce multiple pytest cases. See [unit test workflow runs](https://github.com/vinodkumar1947/CAREC-Project/actions/workflows/test.yml) for results by revision.

## Test state

- **Simulation regression:** `configured-reference-model`
- **Checked-in test files:** 2
- **Test functions discovered:** 11
- **Execution result:** A passing CI result is not stored in the checked-in test evidence; consult the latest CI run.

## Safety scenarios

**Baseline scenarios:** 6

| ID | Scenario | Expected result |
|---|---|---|
| SCN-001 | clear corridor | `OK` |
| SCN-002 | forward obstacle | `OBSTACLE_STOP` |
| SCN-003 | stale command | `COMMAND_STALE` |
| SCN-004 | stale sensor | `SENSOR_STALE` |
| SCN-005 | invalid localization | `LOCALIZATION_INVALID` |
| SCN-006 | latched emergency stop | `ESTOP_LATCHED` |

## Release

**Latest release:** No simulation-first release recorded

---

Progress reflects accepted deliverables and evidence, not contributor activity, commits, or lines of code.
