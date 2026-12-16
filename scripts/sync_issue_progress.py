"""Rebuild the score from reviewed allocations and current GitHub issue states."""
import json
from issue_allocations import REPO, allocate, snapshot
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUTO = ROOT / "evaluation/automatic-points.json"
STATUS = ROOT / "evaluation/status.json"
PLAN = ROOT / "evaluation/issue-points.json"


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate key: {key}")
        result[key] = value
    return result


def completed(issue):
    return issue["state"] == "closed" and issue["state_reason"] == "completed"


def calculate(status, plan, is_completed, automatic=None, issues_by_number=None):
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
        assigned = dict(allocation["issues"])
        for key, entry in (automatic or {}).items():
            if entry["deliverable"] == row["deliverable"] and key not in seen:
                assigned[key] = entry["points"]
        done = [key for key in assigned if is_completed(int(key))]
        earned = allocation["baseline"] + sum(assigned[key] for key in done)
        row["earned"] = min(row["weight"], earned)
        if issues_by_number is not None:
            row["baseline"] = allocation["baseline"]
            row["issues"] = [
                {"number": int(key), "points": points,
                 "title": issues_by_number[int(key)]["title"],
                 "state": issues_by_number[int(key)]["state"],
                 "completed": key in done}
                for key, points in sorted(assigned.items(), key=lambda pair: int(pair[0]))
            ]
        if done:
            row["completed_issues"] = [int(key) for key in done]
        else:
            row.pop("completed_issues", None)
    status["overall_percent"] = sum(row["earned"] for row in rows)


def main():
    original = STATUS.read_text(encoding="utf-8")
    status = json.loads(original)
    plan = json.loads(PLAN.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    issues = snapshot()
    automatic = allocate(issues, plan)
    calculate(status, plan, lambda n: completed(issues[n]), automatic, issues)
    AUTO.write_text(json.dumps(automatic, indent=2) + "\n", encoding="utf-8")
    print(f"Earned progress: {status['overall_percent']}%")
    # Keep the published snapshot time stable across runs with identical data.
    if status != json.loads(original) or not status.get("synced_at"):
        now = datetime.now(timezone.utc)
        status["updated"] = now.date().isoformat()
        status["synced_at"] = now.isoformat(timespec="seconds")
        STATUS.write_text(json.dumps(status, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return issues


if __name__ == "__main__":
    main()
