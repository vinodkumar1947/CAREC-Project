# Requirements and Verification Traceability

The [preliminary risk register](06-safety/risk-register.md) defines CAREC hazard IDs and names. The table below records evidence from the Python reference simulator. Its tests exercise the software behavior described here. Full mitigation of the linked hazards requires additional evidence.

## Simulation requirements

| Requirement | Reference behavior | Hazard | Verification evidence |
|---|---|---|---|
| REQ-SAFE-001 | A command older than 250 ms produces zero motion | HAZ-002 — Unexpected motion | TST-SAFE-001 `test_faults_deterministically_stop` (`COMMAND_STALE`) |
| REQ-SAFE-002 | Required sensor data older than 250 ms produces zero motion | HAZ-003 — Loss of sensing | TST-SAFE-002 `test_faults_deterministically_stop` (`SENSOR_STALE`) |
| REQ-SAFE-003 | Invalid localization produces zero motion | HAZ-004 — Localization failure | TST-SAFE-003 `test_faults_deterministically_stop` (`LOCALIZATION_INVALID`) |
| REQ-SAFE-004 | A forward command at or below the configured obstacle threshold is stopped. The default threshold is 0.6 m | HAZ-001 — Collision | TST-SAFE-004 `test_faults_deterministically_stop` (`OBSTACLE_STOP`) |
| REQ-SAFE-005 | Emergency stop stays latched until the simulator receives an explicitly authorized reset | HAZ-005 — E-stop failure | TST-SAFE-005 `test_emergency_stop_latches_until_authorized_reset` |
| REQ-SAFE-006 | Commands are bounded by configured linear and angular limits | HAZ-006 — Tip-over | TST-SAFE-006 `test_commands_are_limited` checks command bounds. Dynamics and tip-over behavior are unverified |

Tests are in [test_reference_simulation.py](../tests/unit/test_reference_simulation.py). Scenario definitions are listed separately in [baseline.json](../evaluation/scenarios/baseline.json).

## Historical and deferred requirements

| ID | Subject | Evidence status |
|---|---|---|
| REQ-FW-001 | Legacy detector health and processing-loop timing | Archived prototype claim. The test and implementation are absent from the active tree |
| REQ-CYB-001 | Legacy network update restriction | Archived prototype claim. No active firmware build evidence |
| REQ-CYB-002 | Legacy BLE command interface | Archived prototype claim. No active BLE implementation evidence |
| REQ-ADP-001 | Future model-specific physical adapters | Deferred. The [hardware boundary](../hardware/README.md) defines the interface policy. Physical verification remains open |

[Earlier traceability records](https://github.com/vinodkumar1947/CAREC-Project/blob/adb1707fdb19e9002579969e24a825a820e26d1c/docs/traceability.md) retain the original wording. Use the canonical register to review any future links for these requirements.

Pull requests that change reference behavior must update the requirement, hazard mapping, and verification evidence together.
