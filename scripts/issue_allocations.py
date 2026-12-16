"""Classify new CAREC issues from GitHub form answers and repository labels."""
import json
import re
import subprocess

REPO = "vinodkumar1947/CAREC-Project"
LAST_LEGACY_ISSUE = 59
# Open, unscored issues at migration. Keep these eligible after closure and
# reopening without retroactively crediting previously closed work.
BACKFILL = {
    15: ("devex", "beginner"),
    41: ("devex", "beginner"),
    42: ("devex", "beginner"),
    53: ("onboarding", "beginner"),
    54: ("metrics", "beginner"),
    55: ("onboarding", "intermediate"),
    56: ("onboarding", "beginner"),
    57: ("scenario", "beginner"),
    58: ("metrics", "intermediate"),
}
TRACKS = {
    "Reproducible contributor setup": ("devex", "contributor setup", "onboarding"),
    "Digital wheelchair and sensors": ("simulation", "ros2", "ros 2", "sensor fusion"),
    "Safety kernel": ("safety", "safety kernel"),
    "Scenario and metrics framework": ("testing", "scenario", "metrics", "benchmark"),
    "Shared control": ("shared control", "teleoperation"),
    "Supervised navigation": ("navigation", "mapping", "localization"),
    "Perception research": ("ai", "ai/ml", "vision", "perception"),
    "Hardware-in-the-loop validation": ("hil", "hardware in the loop", "hardware-in-the-loop"),
    "Controlled physical validation": ("physical validation",),
}


def snapshot(merged=None, milestones=None):
    pages = json.loads(subprocess.check_output([
        "gh", "api", "--paginate", "--slurp",
        f"repos/{REPO}/issues?state=all&per_page=100&sort=created&direction=asc",
    ]))
    if not pages or not all(isinstance(page, list) for page in pages):
        raise ValueError("Incomplete GitHub response")
    for page in pages:
        for item in page:
            stamp = item.get("pull_request", {}).get("merged_at")
            if merged is not None and stamp:
                author = item.get("user") or {}
                merged.append(dict(number=item["number"], title=item["title"], date=stamp,
                                   author=author.get("login") if author.get("type") == "User" else None))
            milestone = item.get("milestone")
            if milestones is not None and milestone:
                milestones[milestone["number"]] = dict(number=milestone["number"], title=milestone["title"],
                                                       date=milestone.get("closed_at") or milestone["created_at"],
                                                       state=milestone["state"])
    return {i["number"]: i for page in pages for i in page if "pull_request" not in i}


def answer(body, field):
    match = re.search(r"^### " + field + r"[ \t]*\n\s*([^\n#]+)", body, re.M)
    return match[1].strip().lower() if match else ""


def classify(issue, defaults=("", "")):
    track, level = defaults
    labels = sorted(label["name"].lower() for label in issue["labels"])
    body = (issue["body"] or "").replace("\r", "")
    title = issue["title"].lower().replace("-", " ")
    difficulty = next((s.split(":", 1)[1] for s in labels if s.startswith("difficulty:")),
                      answer(body, "Difficulty") or level)
    points = {"advanced": 3, "intermediate": 2}.get(difficulty, 1)
    tracks = [s.split(":", 1)[1].strip().replace("-", " ") for s in labels
              if s.startswith("workstream:")]
    for source in (tracks, [answer(body, "Track")], [track], [title]):
        for name, aliases in TRACKS.items():
            if any(re.search(r"\b" + re.escape(alias) + r"\b", text)
                   for alias in aliases for text in source):
                return name, points
    return None, points


def allocate(issues, plan):
    manual = {int(key) for row in plan.values() for key in row["issues"]}
    assignments = {}
    for number, issue in sorted(issues.items()):
        if number in manual or (number <= LAST_LEGACY_ISSUE and number not in BACKFILL):
            continue
        labels = {label["name"].lower() for label in issue["labels"]}
        if "progress:skip" in labels:
            continue
        # External reporters cannot award themselves credit by closing their own issues.
        if issue["user"]["login"] != REPO.split("/")[0] and "progress:approved" not in labels:
            continue
        category, points = classify(issue, BACKFILL.get(number, ("", "")))
        if category is not None and category not in plan:
            raise ValueError("Unknown scorecard category")
        assignments[str(number)] = {"deliverable": category, "points": points}
    return assignments
