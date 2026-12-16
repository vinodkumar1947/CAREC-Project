import json
import unittest
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import sync_issue_progress as sync
from unittest.mock import patch

from sync_point_labels import changes
from issue_allocations import allocate, snapshot

from sync_issue_progress import PLAN, STATUS, calculate, completed, unique_keys


class ProgressTests(unittest.TestCase):
    def setUp(self):
        self.status = json.loads(STATUS.read_text())
        self.plan = json.loads(PLAN.read_text(), object_pairs_hook=unique_keys)

    def test_snapshot_timestamp(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "status.json"
            path.write_text('{"progress": [], "overall_percent": 0}')
            with patch.object(sync, "STATUS", path), patch.object(sync, "AUTO", path.with_suffix(".auto")), \
                    patch.object(sync, "snapshot", return_value={}), patch.object(sync, "PLAN", path.with_suffix(".plan")):
                sync.PLAN.write_text("{}")
                sync.main()
                data = json.loads(path.read_text())
                stamp = datetime.fromisoformat(data["synced_at"])
                self.assertIsNotNone(stamp.tzinfo)
                self.assertEqual(data["updated"], stamp.date().isoformat())
                data["synced_at"] = "2020-01-01T00:00:00+00:00"
                path.write_text(json.dumps(data))
                sync.main()
                self.assertEqual(json.loads(path.read_text()), data)
                path.write_text(json.dumps(dict(data, overall_percent=1)))
                sync.main()
                self.assertNotEqual(json.loads(path.read_text())["synced_at"], data["synced_at"])

    def test_label_reconciliation(self):
        issues = {1: self.issue(labels=["bug", "points: 1", "points: 3"]),
                  2: self.issue(labels=["points: 2", "ready"]),
                  3: self.issue(labels=["points: 5", "points: review"]),
                  4: self.issue(labels=["difficulty:advanced"])}
        target = {1: "points: 3", 2: "points: 4", 4: "points: 3"}
        updates = list(changes(issues, target))
        self.assertEqual(updates, [(1, "remove", "points: 1"), (2, "add", "points: 4"),
                                   (2, "remove", "points: 2"), (3, "remove", "points: 5"),
                                   (4, "add", "points: 3")])
        for number, action, name in updates:
            labels = issues[number]["labels"]
            if action == "add":
                labels.append({"name": name})
            else:
                labels.remove({"name": name})
        self.assertEqual(list(changes(issues, target)), [])

    def test_public_issue_details(self):
        row = {"deliverable": "A", "weight": 5}
        plan = {"A": {"baseline": 1, "issues": {"1": 2}}}
        auto = {str(i): {"deliverable": "A", "points": 3} for i in range(1, 4)}
        issues = {1: dict(title="First", state="closed", state_reason="completed"),
                  2: dict(title="Second", state="open", state_reason=None),
                  3: dict(title="Third", state="closed", state_reason="not_planned")}
        calculate({"progress": [row]}, plan, lambda n: completed(issues[n]), auto, issues)
        self.assertEqual(row["earned"], 3)
        self.assertEqual(row["baseline"], 1)
        self.assertEqual(row["issues"], [
            dict(number=1, title="First", state="closed", points=2, completed=True),
            dict(number=2, title="Second", state="open", points=3, completed=False),
            dict(number=3, title="Third", state="closed", points=3, completed=False),
        ])

    def test_support_and_availability(self):
        auto = allocate({15: dict(self.issue(), body="")}, self.plan)
        calculate(self.status, self.plan, lambda n: n == 15, auto)
        self.assertEqual(self.status["overall_percent"], 5)
        issue = dict(self.issue(labels=["ready"]), state="open", body="### Depends on\n\n#20 and #25\n### Outcome\n#30")
        self.assertTrue(sync.issue_details(issue)["ready"])
        self.assertEqual(sync.issue_details(issue)["dependencies"], [20, 25])
        self.assertFalse(sync.issue_details(dict(issue, assignees=[{}]))["ready"])
        issue["labels"].append({"name": "blocked"})
        self.assertFalse(sync.issue_details(issue)["ready"])

    def test_history_and_people(self):
        state = {"progress": [], "overall_percent": 5}
        merges = [dict(author="person", date="2026-01-01"), dict(author=None, date="2026-02-01")]
        for value in (5, 5, 8, 5):
            state["overall_percent"] = value
            sync.dashboard(state, {}, merges, {})
        self.assertEqual([v for _, v in state["history"]], [5, 8, 5])
        self.assertEqual(state["contributors"], [("person", 1)])

    def test_real_plan(self):
        calculate(self.status, self.plan, lambda _: True)
        self.assertLessEqual(self.status["overall_percent"], 100)

    def test_replay_merge_and_reopen(self):
        state = {"progress": [{"deliverable": "A", "weight": 10, "earned": 1}]}
        plan = {"A": {"baseline": 1, "issues": {"10": 3, "12": 2}}}
        for done, score in [([], 1), ([10], 4), ([10], 4), ([10, 12], 6), ([12], 3), ([], 1)]:
            calculate(state, plan, done.__contains__)
            self.assertEqual(state["overall_percent"], score)
            self.assertEqual(state["progress"][0].get("completed_issues", []), done)

    def test_invalid_allocations(self):
        with self.assertRaises(ValueError):
            json.loads('{"1": 2, "1": 3}', object_pairs_hook=unique_keys)
        for allocation in ({"16": 1}, {"98": 1000}):
            self.plan["Digital wheelchair and sensors"]["issues"] = allocation
            with self.assertRaises(ValueError):
                calculate(self.status, self.plan, lambda _: False)

    def issue(self, track="Safety", level="Intermediate", labels=()):
        return {"user": {"login": "vinodkumar1947"}, "title": "[TASK] Check limits",
                "labels": [{"name": label} for label in labels],
                "body": f"### Track\r\n\r\n{track}\r\n\r\n### Difficulty\r\n\r\n{level}"}

    def test_backfill_survives_closure_and_respects_overrides(self):
        issues = {n: dict(self.issue(), body="", state="closed", state_reason="completed")
                  for n in (15, 16, 35, 41, 42, 53, 54, 55, 56, 57, 58)}
        auto = allocate(issues, self.plan)
        self.assertEqual(set(auto), set("15 41 42 53 54 55 56 57 58".split()))
        self.assertTrue(all(entry["deliverable"] in self.plan for entry in auto.values()))
        self.assertEqual(auto["58"]["points"], 2)
        issues[58]["labels"] = [{"name": "difficulty:advanced"}]
        self.assertEqual(allocate(issues, self.plan)["58"]["points"], 3)
        calculate(self.status, self.plan, lambda n: n == 58, auto)
        self.assertEqual(self.status["overall_percent"], 7)
        calculate(self.status, self.plan, lambda n: False, auto)
        self.assertEqual(self.status["overall_percent"], 5)

    def test_form_and_labels(self):
        issues = {60: self.issue(), 61: self.issue(labels=["workstream:vision", "difficulty:advanced"]),
                  62: self.issue("Other", "Beginner"), 63: self.issue(labels=["progress:skip"])}
        auto = allocate(issues, self.plan)
        self.assertEqual(auto["60"], {"deliverable": "Safety kernel", "points": 2})
        self.assertEqual(auto["61"], {"deliverable": "Perception research", "points": 3})
        self.assertEqual(auto["62"], {"deliverable": None, "points": 1})
        self.assertNotIn("63", auto)

    def test_completion_cap_and_override(self):
        issues = {60: self.issue("Navigation", "Advanced")}
        auto = allocate(issues, self.plan)
        for done, expected in [([], 0), ([60], 3), ([28, 29, 60], 10), ([28, 29], 8)]:
            calculate(self.status, self.plan, done.__contains__, auto)
            nav = next(r for r in self.status["progress"] if r["deliverable"] == "Supervised navigation")
            self.assertEqual(nav["earned"], expected)
        self.plan["Safety kernel"]["issues"]["60"] = 1
        self.assertFalse(allocate(issues, self.plan))

    @patch("issue_allocations.subprocess.check_output")
    def test_paginated_issues_and_reporter_permissions(self, api):
        external = dict(self.issue(), number=61, user={"login": "visitor"})
        api.return_value = json.dumps([[dict(self.issue(), number=59), {"pull_request": {}}],
                                       [dict(self.issue(), number=60), external]])
        issues = snapshot()
        self.assertEqual(list(allocate(issues, self.plan)), ["60"])
        issues[61]["labels"].append({"name": "progress:approved"})
        self.assertIn("61", allocate(issues, self.plan))

    def test_completion_reason(self):
        for reason in ["not_planned", "duplicate", None, "completed"]:
            self.assertEqual(completed(dict(state="closed", state_reason=reason)), reason == "completed")


if __name__ == "__main__":
    unittest.main()
