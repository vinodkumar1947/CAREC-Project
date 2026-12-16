#!/usr/bin/env python3
"""Check CAREC evidence references without importing application code or pytest."""

import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTER = "docs/06-safety/risk-register.md"
TRACE = "docs/traceability.md"
TESTS = "tests/unit/test_reference_simulation.py"
SCENARIOS = "evaluation/scenarios/baseline.json"
FAULT_TEST = "test_faults_deterministically_stop"

# Changes to these pairings require review alongside the matrix.
# Hazard IDs, reference test, scenario ID and expected outcome.
REFERENCE = {
    "REQ-SAFE-001": ("HAZ-002", FAULT_TEST, "SCN-003", "COMMAND_STALE"),
    "REQ-SAFE-002": ("HAZ-003", FAULT_TEST, "SCN-004", "SENSOR_STALE"),
    "REQ-SAFE-003": ("HAZ-004", FAULT_TEST, "SCN-005", "LOCALIZATION_INVALID"),
    "REQ-SAFE-004": ("HAZ-001", FAULT_TEST, "SCN-002", "OBSTACLE_STOP"),
    "REQ-SAFE-005": ("HAZ-002, HAZ-005", "test_emergency_stop_latches_until_authorized_reset",
                     "SCN-006", "ESTOP_LATCHED"),
    "REQ-SAFE-006": ("HAZ-006", "test_commands_are_limited", "None", None),
}
# Pin the reviewed meanings as well as the identifiers. These are structural
# checks. Only executing the tests exercises the supervisor.
STATEMENTS = {
    "REQ-SAFE-001": "A command older than 250 ms produces zero motion",
    "REQ-SAFE-002": "Required sensor data older than 250 ms produces zero motion",
    "REQ-SAFE-003": "Invalid localization produces zero motion",
    "REQ-SAFE-004": "A forward obstacle at or below 0.60 m blocks forward motion",
    "REQ-SAFE-005": "E-stop requires authorized reset and a new request after reset",
    "REQ-SAFE-006": "Requests are bounded to configured linear and angular limits",
}
HAZARD_NAMES = {
    "HAZ-001": "Collision",
    "HAZ-002": "Unexpected motion",
    "HAZ-003": "Loss of sensing",
    "HAZ-004": "Localization failure",
    "HAZ-005": "E-stop failure",
    "HAZ-006": "Tip-over",
    "HAZ-007": "Drop/stair event",
    "HAZ-008": "AI misclassification",
    "HAZ-009": "Compute failure",
    "HAZ-011": "Motor-controller failure",
    "HAZ-012": "Unauthorized caregiver control",
    "HAZ-013": "Unauthorized firmware update",
}

OTHER = {
    "REQ-FW-001": ("HAZ-003, HAZ-009", "Unavailable", "None", "Historical"),
    "REQ-CYB-001": ("HAZ-013", "Unavailable", "None", "Historical"),
    "REQ-CYB-002": ("HAZ-012", "Unavailable", "None", "Historical"),
    "REQ-ADP-001": ("HAZ-002, HAZ-011", "ADR-0004, ADR-0009", "None", "Design only"),
}


def read(root, path):
    file = root / path
    if not file.is_file() or not (text := file.read_text(encoding="utf-8").strip()):
        raise ValueError(f"Missing or empty evidence file: {path}")
    return text


def table(root, path, prefix, columns):
    rows = {}
    for number, line in enumerate(read(root, path).splitlines(), 1):
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        key = cells[0]
        if not key.startswith(prefix):
            continue
        if key in rows or len(cells) != columns or not all(cells):
            raise ValueError(f"{path}:{number}: duplicate or malformed {key}")
        rows[key] = cells[1:]
    return rows


def fault_reasons(function):
    # Read only the expected reason column. Inputs can contain Command calls.
    for mark in function.decorator_list:
        if (isinstance(mark, ast.Call) and isinstance(mark.func, ast.Attribute)
                and mark.func.attr == "parametrize" and len(mark.args) >= 2
                and ast.literal_eval(mark.args[0]) == ("fault", "reason")
                and isinstance(mark.args[1], (ast.List, ast.Tuple))):
            return {ast.literal_eval(case.elts[1]) for case in mark.args[1].elts
                    if isinstance(case, ast.Tuple) and len(case.elts) == 2}
    raise ValueError(f"{TESTS}: cannot find fault and reason cases for {FAULT_TEST}")


def validate(root):
    rows = table(root, TRACE, "REQ-", 6)
    hazards = table(root, REGISTER, "HAZ-", 9)
    expected = REFERENCE.keys() | OTHER.keys()
    if rows.keys() != expected:
        raise ValueError(f"{TRACE}: missing or unreviewed requirements: {sorted(expected ^ rows.keys())}")

    for path in ("docs/06-safety/failure-modes.md", "autonomy_ws/carec_simulation/core.py",
                 "docs/11-decisions/ADR-0004-motor-control-interface.md",
                 "docs/11-decisions/ADR-0009-stable-ros-interfaces.md"):
        read(root, path)

    scenarios = {}
    for case in json.loads(read(root, SCENARIOS))["scenarios"]:
        key = case["id"]
        if not key or key in scenarios:
            raise ValueError(f"{SCENARIOS}: duplicate or empty scenario ID {key!r}")
        scenarios[key] = case["expected"]
    outcomes = {"SCN-001": "OK"}
    tree = ast.parse(read(root, TESTS), filename=TESTS)
    tests = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    contracts = OTHER.copy()
    for req, (hazard, name, scenario, reason) in REFERENCE.items():
        if name not in tests:
            raise ValueError(f"{req}: missing {name} in {TESTS}")
        if scenario != "None":
            outcomes[scenario] = reason
        if name == FAULT_TEST:
            if reason not in fault_reasons(tests[name]):
                raise ValueError(f"{req}: {TESTS} lacks parameter {reason}")
            name += f"[{reason}]"
        evidence = f"TST-SAFE-{req[-3:]} `{name}`"
        if rows[req][0] != STATEMENTS[req]:
            raise ValueError(f"{req} statement changed without review")
        if req in ("REQ-SAFE-001", "REQ-SAFE-002"):
            if "test_exact_timeout_boundaries" not in tests:
                raise ValueError(f"{req}: missing test_exact_timeout_boundaries")
            evidence += " and `test_exact_timeout_boundaries`"
        if req == "REQ-SAFE-004":
            if "test_forward_stop_boundary" not in tests:
                raise ValueError(f"{req}: missing test_forward_stop_boundary in {TESTS}")
            evidence += " and `test_forward_stop_boundary`"
        contracts[req] = (hazard, evidence, scenario, "Reference model")

    for key, outcome in outcomes.items():
        if scenarios.get(key) != outcome:
            raise ValueError(f"{SCENARIOS}: expected {key} with outcome {outcome}")
    for req, contract in contracts.items():
        actual = rows[req][1:]  # The first column after the ID is the statement.
        for field, value, wanted in zip(("hazards", "evidence", "scenario", "scope"), actual, contract):
            if value != wanted:
                raise ValueError(f"{TRACE}: {req} {field}: expected {wanted}, found {value}")
        for hazard in actual[0].split(", "):
            if hazard not in hazards:
                raise ValueError(f"{req}: {hazard} missing from {REGISTER}")
            if hazards[hazard][0] != HAZARD_NAMES[hazard]:
                raise ValueError(f"{hazard} name changed without review")
    return f"Traceability valid: {len(rows)} requirements, {len(REFERENCE)} reference requirements, {len(scenarios)} scenarios"


if __name__ == "__main__":
    try:
        print(validate(ROOT))
    except (ValueError, KeyError, TypeError, SyntaxError, OSError) as error:
        raise SystemExit(f"Traceability check failed: {error}") from error
