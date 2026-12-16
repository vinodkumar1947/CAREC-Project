"""Mirror estimates on issues without replacing unrelated GitHub labels."""
import argparse
import json
import re
import subprocess
from urllib.parse import quote

from issue_allocations import REPO, snapshot
from sync_issue_progress import AUTO, PLAN


def estimates():
    manual = json.loads(PLAN.read_text())
    automatic = json.loads(AUTO.read_text())
    values = {int(n): entry["points"] for n, entry in automatic.items()}
    for row in manual.values():
        values.update({int(n): value for n, value in row["issues"].items()})
    return {n: f"points: {value}" for n, value in values.items()}


def changes(issues, desired):
    for number, issue in issues.items():
        current = {label["name"] for label in issue["labels"]
                   if re.fullmatch(r"points: [0-9]+", label["name"])}
        target = desired.get(number)
        if target and target not in current:
            yield number, "add", target
        for stale in sorted(current - {target}):
            yield number, "remove", stale


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Modify labels on GitHub")
    args = parser.parse_args()
    desired = estimates()
    if not args.apply:
        for number, action, label in changes(snapshot(), desired):
            print(f"#{number} {action} {label}")
        return
    existing = set(subprocess.check_output([
        "gh", "api", "--paginate", f"repos/{REPO}/labels?per_page=100",
        "--jq", ".[].name",
    ], text=True).splitlines())
    for label in sorted(set(desired.values()) - existing):
        subprocess.run(["gh", "label", "create", label, "--repo", REPO,
                        "--color", "C5DEF5", "--description", "Assigned CAREC issue estimate"],
                       check=True)
    for number, action, label in changes(snapshot(), desired):
        endpoint = f"repos/{REPO}/issues/{number}/labels"
        print(f"#{number} {action} {label}", flush=True)
        if action == "add":
            subprocess.run(["gh", "api", "--silent", "-X", "POST", endpoint,
                            "-f", f"labels[]={label}"], check=True)
        else:
            subprocess.run(["gh", "api", "--silent", "-X", "DELETE",
                            f"{endpoint}/{quote(label, safe='')}"], check=True)


if __name__ == "__main__":
    main()
