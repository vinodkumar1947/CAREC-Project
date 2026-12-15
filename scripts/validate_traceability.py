#!/usr/bin/env python3
"""Validate links from simulation requirements to the hazard register and tests."""

import ast
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read_text(path: str) -> str:
    try:
        return (ROOT / path).read_text(encoding="utf-8")
    except OSError as error:
        raise SystemExit(f"Cannot read traceability source {path}: {error.strerror}") from error


def table_rows(document: str):
    for line in document.splitlines():
        if line.startswith("|") and line.endswith("|"):
            yield [cell.strip() for cell in line[1:-1].split("|")]


def main() -> None:
    hazards = {}
    for hazard_id, name, *_ in table_rows(read_text("docs/06-safety/risk-register.md")):
        if re.fullmatch(r"HAZ-\d{3}", hazard_id):
            if hazard_id in hazards:
                raise SystemExit(f"Duplicate hazard ID in risk register: {hazard_id}")
            hazards[hazard_id] = name

    sources = sorted((ROOT / "tests/unit").rglob("test_*.py"))
    test_names = {
        node.name
        for path in sources
        for node in ast.parse(read_text(str(path.relative_to(ROOT))), filename=str(path)).body
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
    }
    trace = read_text("docs/traceability.md")
    _, heading, simulation = trace.partition("## Simulation requirements\n")
    active, next_heading, _ = simulation.partition("## Historical and deferred requirements\n")
    if not heading or not next_heading:
        raise SystemExit("Traceability must separate simulation requirements from historical and deferred work")

    requirements = set()
    linked_hazards = set()
    for requirement, *cells in table_rows(active):
        if not re.fullmatch(r"REQ-[A-Z]+-\d{3}", requirement):
            continue
        if requirement in requirements or len(cells) != 3:
            raise SystemExit(f"Duplicate or malformed simulation requirement: {requirement}")
        _, hazard, evidence = cells
        hazard_id, sep, name = hazard.partition(" — ")
        if not sep or hazard_id not in hazards:
            raise SystemExit(f"{requirement}: unknown or missing hazard reference: {hazard!r}")
        if hazards[hazard_id] != name:
            raise SystemExit(f"{requirement}: {hazard_id} is {hazards[hazard_id]!r}, found {name!r}")
        cited_tests = set(re.findall(r"`(test_\w+)`", evidence))
        if not cited_tests or cited_tests - test_names:
            raise SystemExit(f"{requirement}: missing or unknown unit test evidence: {sorted(cited_tests - test_names)}")
        requirements.add(requirement)
        linked_hazards.add(hazard_id)

    if not requirements:
        raise SystemExit("No simulation requirements found in traceability table")
    scenarios = json.loads(read_text("evaluation/scenarios/baseline.json"))["scenarios"]
    scenario_ids = [item["id"] for item in scenarios]
    if len(scenario_ids) != len(set(scenario_ids)):
        raise SystemExit("Scenario IDs must be unique")
    print(
        f"Traceability valid: {len(requirements)} simulation requirements, "
        f"{len(linked_hazards)} linked hazards, {len(scenarios)} scenario definitions"
    )


if __name__ == "__main__":
    main()
