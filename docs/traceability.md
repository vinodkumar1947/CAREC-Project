# Requirements and verification traceability

The [risk register](06-safety/risk-register.md) owns hazard IDs. The [failure modes](06-safety/failure-modes.md) describe preliminary responses. HAZ-001 through HAZ-012 remain open. HAZ-013 is proposed. A reference test covers only the stated software behavior.

| Requirement | Statement | Hazards | Evidence | Scenario | Scope |
|---|---|---|---|---|---|
| REQ-SAFE-001 | A command older than 250 ms produces zero motion | HAZ-002 | TST-SAFE-001 `test_faults_deterministically_stop[COMMAND_STALE]` and `test_exact_timeout_boundaries` | SCN-003 | Reference model |
| REQ-SAFE-002 | Required sensor data older than 250 ms produces zero motion | HAZ-003 | TST-SAFE-002 `test_faults_deterministically_stop[SENSOR_STALE]` and `test_exact_timeout_boundaries` | SCN-004 | Reference model |
| REQ-SAFE-003 | Invalid localization produces zero motion | HAZ-004 | TST-SAFE-003 `test_faults_deterministically_stop[LOCALIZATION_INVALID]` | SCN-005 | Reference model |
| REQ-SAFE-004 | A forward obstacle at or below 0.60 m blocks forward motion | HAZ-001 | TST-SAFE-004 `test_faults_deterministically_stop[OBSTACLE_STOP]` and `test_forward_stop_boundary` | SCN-002 | Reference model |
| REQ-SAFE-005 | E-stop requires authorized reset and a new request after reset | HAZ-002, HAZ-005 | TST-SAFE-005 `test_emergency_stop_latches_until_authorized_reset` | SCN-006 | Reference model |
| REQ-SAFE-006 | Requests are bounded to configured linear and angular limits | HAZ-006 | TST-SAFE-006 `test_commands_are_limited` | None | Reference model |
| REQ-FW-001 | Detector faults or overruns must report degraded health and producers must reject stale results | HAZ-003, HAZ-009 | Unavailable | None | Historical |
| REQ-CYB-001 | Operational builds must disable network OTA | HAZ-013 | Unavailable | None | Historical |
| REQ-CYB-002 | BLE must expose no unauthenticated command characteristic | HAZ-012 | Unavailable | None | Historical |
| REQ-ADP-001 | Model-specific physical adapters must accept only supervisor-approved motion | HAZ-002, HAZ-011 | ADR-0004, ADR-0009 | None | Design only |

## Reset and timing in the reference simulation

Under [ADR-0009](11-decisions/ADR-0009-stable-ros-interfaces.md), reset alone cannot resume motion. The most recent sample must show a released stop and pass the supervisor checks. Only the boolean `True` represents reset authorization. The model has no reset timestamp, so the first valid evaluation after reset establishes a time boundary and outputs zero. Commands stamped at or before that boundary remain blocked (`POST_RESET_WAIT`). A later request must pass the usual checks. A renewed stop takes priority.

The simulation assumes a single clock epoch. A backward timestamp produces zero motion until the clock catches up. Start a new simulation for a new epoch. The model cannot distinguish a large forward time step from a clock jump. The tests `test_clock_rollback_rejects_even_consistent_stamps` and `test_malformed_input_stops` exercise invalid inputs. The validator checks identifiers, reviewed titles and statements, and named test parameters. Run pytest to exercise the behavior.

## Evidence limits and mapping changes

- The [reference tests](../tests/unit/test_reference_simulation.py) exercise the [Python model](../autonomy_ws/carec_simulation/core.py). Brackets identify expected fault reasons. [Scenario IDs](../evaluation/scenarios/baseline.json) identify expected behaviors, not execution logs. SCN-001 is the clear-path baseline. Command limiting addresses one contributor to tip-over risk. The model does not test stability or physical reset authorization.
- Detector loss and overruns concern sensing and compute availability. The former HAZ-007 link described a drop or stair. Historical TST-FW-001 (`health_supervisor_test.cpp`) is absent from this revision.
- Network updates concern firmware integrity. Proposed HAZ-013 replaces the AI misclassification link HAZ-008. Unauthenticated BLE commands concern unauthorized remote control under HAZ-012, previously linked to compute failure HAZ-009. The current tree lacks the firmware, OTA build check and BLE interface evidence. All three historical rows need fresh evidence before receiving implementation credit.
- An adapter accepting an unapproved command risks unexpected motion or controller mismatch. HAZ-012 covers remote access separately. [ADR-0009](11-decisions/ADR-0009-stable-ros-interfaces.md) establishes command ownership. [ADR-0004](11-decisions/ADR-0004-motor-control-interface.md) remains proposed. No physical verification is claimed.

Update the matrix, validator expectations and relevant tests together when changing these contracts. Run `python3 scripts/validate_traceability.py` and `python3 -m pytest tests/unit -v` separately.
