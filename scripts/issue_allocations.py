"""Classify new CAREC issues from GitHub form answers and repository labels."""
import json
import re
import subprocess

REPO = "vinodkumar1947/CAREC-Project"
LAST_LEGACY_ISSUE = 59
TRACKS = {
    "Reproducible contributor setup": ("devex", "contributor setup", "onboarding"),
    "Digital wheelchair and sensors": ("simulation", "ros2", "ros 2", "sensor fusion"),
    "Safety kernel": ("safety", "safety kernel"),
    "Scenario and metrics framework": ("testing", "scenario", "metrics", "benchmark"),
    "Shared control": ("shared control", "teleoperation"),
    "Supervised navigation": ("navigation", "mapping", "localization"),
    "Perception research": ("ai", "ai/ml", "vision", "perception"),
    "Hardware-in-the-loop validation": ("hil", "hardware in the loop"),
    "Controlled physical validation": ("physical validation",),
}


def snapshot():
    pages = json.loads(subprocess.check_output([
        "gh", "api", "--paginate", "--slurp",
        f"repos/{REPO}/issues?state=all&per_page=100&sort=created&direction=asc",
    ]))
    if not pages or not all(isinstance(page, list) for page in pages):
        raise ValueError("Incomplete GitHub response")
    return {i["number"]: i for page in pages for i in page if "pull_request" not in i}


def answer(body, field):
    match = re.search(r"^### " + field + r"[ \t]*\n\s*([^\n#]+)", body, re.M)
    return match[1].strip().lower() if match else ""


def classify(issue):
    labels = sorted(label["name"].lower() for label in issue["labels"])
    body = (issue["body"] or "").replace("\r", "")
    title = issue["title"].lower().replace("-", " ")
    difficulty = next((s.split(":", 1)[1] for s in labels if s.startswith("difficulty:")),
                      answer(body, "Difficulty"))
    points = {"advanced": 3, "intermediate": 2}.get(difficulty, 1)
    tracks = [s.split(":", 1)[1].strip().replace("-", " ") for s in labels
              if s.startswith("workstream:")]
    for source in (tracks, [answer(body, "Track")], [title]):
        for name, aliases in TRACKS.items():
            if any(re.search(r"\b" + re.escape(alias) + r"\b", text)
                   for alias in aliases for text in source):
                return name, points
    return None, points


def allocate(issues, plan):
    manual = {int(key) for row in plan.values() for key in row["issues"]}
    assignments = {}
    for number, issue in sorted(issues.items()):
        if number <= LAST_LEGACY_ISSUE or number in manual:
            continue
        labels = {label["name"].lower() for label in issue["labels"]}
        if "progress:skip" in labels:
            continue
        # External reporters cannot award themselves credit by closing their own issues.
        if issue["user"]["login"] != REPO.split("/")[0] and "progress:approved" not in labels:
            continue
        category, points = classify(issue)
        if category is not None and category not in plan:
            raise ValueError("Unknown scorecard category")
        assignments[str(number)] = {"deliverable": category, "points": points}
    return assignments
