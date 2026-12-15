"""Rebuild the score from reviewed allocations and current GitHub issue states."""
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "vinodkumar1947/CAREC-Project"
STATUS = ROOT / "evaluation/status.json"
PLAN = ROOT / "evaluation/issue-points.json"


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate key: {key}")
        result[key] = value
    return result


def completed(number):
    result = subprocess.check_output([
        "gh", "api", f"repos/{REPO}/issues/{number}",
        "--jq", "{html_url, number, state, state_reason, is_pr: has(\"pull_request\")}",
    ])
    issue = json.loads(result)
    if issue["html_url"] != f"https://github.com/{REPO}/issues/{number}":
        raise ValueError(f"Check transferred issue #{number}")
    if issue["number"] != number or issue["is_pr"] or issue["state"] not in ("open", "closed"):
        raise ValueError(f"Expected a CAREC issue for #{number}")
    return issue["state"] == "closed" and issue["state_reason"] == "completed"


def calculate(status, plan, is_completed):
    rows = status["progress"]
    if sorted(plan) != sorted(row["deliverable"] for row in rows):
        raise ValueError("Scorecard and issue plan must cover the same deliverables")
    seen = set()
    for row in rows:
        allocation = plan[row["deliverable"]]
        baseline, issues = allocation["baseline"], allocation["issues"]
        if type(baseline) is not int or baseline < 0:
            raise ValueError("Invalid baseline")
        for key, points in issues.items():
            if not key.isdecimal() or int(key) < 1 or str(int(key)) != key or key in seen:
                raise ValueError(f"Invalid or duplicate issue #{key}")
            seen.add(key)
            if type(points) is not int or points <= 0:
                raise ValueError("Expected positive integer points")
        if baseline + sum(issues.values()) > row["weight"]:
            raise ValueError("Issue allocation exceeds deliverable weight")

    for row in rows:
        allocation = plan[row["deliverable"]]
        done = [key for key in allocation["issues"] if is_completed(int(key))]
        row["earned"] = allocation["baseline"] + sum(allocation["issues"][key] for key in done)
        if done:
            row["completed_issues"] = [int(key) for key in done]
        else:
            row.pop("completed_issues", None)
    status["overall_percent"] = sum(row["earned"] for row in rows)


def main():
    original = STATUS.read_text(encoding="utf-8")
    status = json.loads(original)
    plan = json.loads(PLAN.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    calculate(status, plan, completed)
    print(f"Earned progress: {status['overall_percent']}%")
    if status != json.loads(original):
        status["updated"] = datetime.now(timezone.utc).date().isoformat()
        STATUS.write_text(json.dumps(status, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
