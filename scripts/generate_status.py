#!/usr/bin/env python3
"""Generate the CAREC project scorecard and README chart from checked-in evidence."""

import argparse
import ast
import json
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
STATUS = ROOT / "evaluation/status.json"
SCENARIOS = ROOT / "evaluation/scenarios/baseline.json"
OUTPUT = ROOT / "docs/status/PROJECT_SCORECARD.md"


CHART = ROOT / "assets/readme/project-progress.svg"


def dashboard(status: dict) -> str:
    """Use one scale across rows so point values are directly comparable."""
    rows = status["progress"]
    scale = 400 / max(row["weight"] for row in rows)
    height = 162 + len(rows) * 39
    milestone = escape(status["milestone"].replace("-", " ").title())
    percent = status["overall_percent"]
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{height}" '
        f'viewBox="0 0 960 {height}" role="img" aria-labelledby="title description">',
        f'<title id="title">{milestone} — {percent}% earned</title>',
        '<desc id="description">Points earned and available for each deliverable, out of 100 total.</desc>',
        f'<rect width="960" height="{height}" rx="16" fill="#0b172b"/>',
        '<g font-family="Arial, sans-serif" fill="#f2f7ff">',
        f'<text x="32" y="48" font-size="32" font-weight="bold">{milestone}</text>',
        f'<text x="32" y="80" font-size="19" fill="#aec3dd">Updated {escape(status["updated"])}'
        f'  ·  {status["safety_scenarios"]} baseline scenarios</text>',
        f'<text x="926" y="52" text-anchor="end" font-size="46" font-weight="bold" fill="#4fe1c2">{percent}%</text>',
        '<text x="926" y="80" text-anchor="end" font-size="18">Overall progress</text>',
        '<path d="M32 99H928" stroke="#395270"/>',
        '<g font-size="16" fill="#aec3dd" font-weight="bold">',
        '<text x="32" y="128">DELIVERABLE</text>',
        '<text x="386" y="128">WEIGHTED POINTS</text>',
        '<text x="926" y="128" text-anchor="end">EARNED / TOTAL</text>',
        '</g>',
    ]
    for index, item in enumerate(rows):
        y = 164 + index * 39
        earned, weight = item["earned"], item["weight"]
        lines.append(f'<text x="32" y="{y}" font-size="20">{escape(item["deliverable"])}</text>')
        for points, color in [(weight, "#405a78"), (earned, "#4fe1c2")]:
            if points:
                lines.append(f'<rect x="386" y="{y-13}" width="{points*scale:.2f}" '
                             f'height="12" rx="3" fill="{color}"/>')
        lines.append(f'<text x="926" y="{y}" text-anchor="end" font-size="20">'
                     f'{earned} / {weight}</text>')
    return "\n".join(lines + ["</g>", "</svg>", ""])


def generate() -> dict:
    subprocess.run(
        [sys.executable, str(ROOT / "scripts/validate_status.py")],
        check=True,
    )

    status = json.loads(STATUS.read_text(encoding="utf-8"))
    scenarios = json.loads(SCENARIOS.read_text(encoding="utf-8"))["scenarios"]

    if len(scenarios) != status["safety_scenarios"]:
        raise SystemExit("Update safety_scenarios to match evaluation/scenarios/baseline.json")

    test_files = sorted((ROOT / "tests").rglob("test_*.py"))
    test_functions = []
    for path in test_files:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        test_functions.extend(
            node.name for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name.startswith("test_")
        )

    lines = [
        "# Project Scorecard",
        "",
        f"**Status date:** {status['updated']}",
        "",
        f"**Current milestone:** {status['milestone'].replace('-', ' ').title()}",
        "",
        f"**Overall simulation-autonomy program:** {status['overall_percent']}% earned",
        "",
        "This scorecard uses [project status](../../evaluation/status.json), [unit tests](../../tests/unit/) and [baseline scenarios](../../evaluation/scenarios/baseline.json). See the [roadmap](../../ROADMAP.md) for the proposed M0 integration milestone.",
        "",
        "The existing firmware prototype is tracked separately because it does not satisfy the new simulation-autonomy milestones.",
        "",
        "## Earned progress",
        "",
        "| Deliverable | Weight | Earned | Evidence |",
        "|---|---:|---:|---|",
    ]

    for item in status["progress"]:
        evidence = item["evidence"]
        if item.get("completed_issues"):
            links = ", ".join(
                f"[#{n}](https://github.com/vinodkumar1947/CAREC-Project/issues/{n})"
                for n in item["completed_issues"]
            )
            evidence = f"Completed: {links}. Baseline: {evidence}"
        lines.append(
            f"| {item['deliverable']} | {item['weight']}% | "
            f"{item['earned']}% | {evidence} |"
        )

    lines.extend([
        "",
        "Counts cover Python tests only. One parameterized function can produce multiple pytest cases. See [unit test workflow runs](https://github.com/vinodkumar1947/CAREC-Project/actions/workflows/test.yml) for results by revision.",
        "",
        "## Test state",
        "",
        f"- **Simulation regression:** `{status['simulation_regression']}`",
        f"- **Checked-in test files:** {len(test_files)}",
        f"- **Test functions discovered:** {len(test_functions)}",
        "- **Execution result:** A passing CI result is not stored in the checked-in test evidence; consult the latest CI run.",
        "",
        "## Safety scenarios",
        "",
        f"**Baseline scenarios:** {len(scenarios)}",
        "",
        "| ID | Scenario | Expected result |",
        "|---|---|---|",
    ])

    for scenario in scenarios:
        lines.append(
            f"| {scenario['id']} | {scenario['name']} | `{scenario['expected']}` |"
        )

    release = status["latest_release"] or "No simulation-first release recorded"
    lines.extend([
        "",
        "## Release",
        "",
        f"**Latest release:** {release}",
        "",
        "---",
        "",
        "Progress reflects accepted deliverables and evidence, not contributor activity, commits, or lines of code.",
        "",
    ])

    return {OUTPUT: "\n".join(lines), CHART: dashboard(status)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Fail if the scorecard or README chart is missing or stale",
    )
    args = parser.parse_args()

    for path, expected in generate().items():
        name = path.relative_to(ROOT)
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != expected:
                raise SystemExit(f"{name} is stale. Run python3 scripts/generate_status.py")
            print(f"{name} is up to date.")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(expected, encoding="utf-8")
            print(f"Generated {name}")


if __name__ == "__main__":
    main()
