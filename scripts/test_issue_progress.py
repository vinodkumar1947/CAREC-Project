import json
import unittest
from unittest.mock import patch

from sync_issue_progress import PLAN, STATUS, calculate, completed, unique_keys


class ProgressTests(unittest.TestCase):
    def setUp(self):
        self.status = json.loads(STATUS.read_text())
        self.plan = json.loads(PLAN.read_text(), object_pairs_hook=unique_keys)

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

    @patch("sync_issue_progress.subprocess.check_output")
    def test_completion_reason_and_pr_exclusion(self, api):
        for reason in ["not_planned", "duplicate", None, "completed"]:
            api.return_value = json.dumps(dict(html_url="https://github.com/vinodkumar1947/CAREC-Project/issues/12", number=12, state="closed", state_reason=reason, is_pr=False))
            self.assertEqual(completed(12), reason == "completed")
        api.return_value = json.dumps(dict(html_url="https://github.com/vinodkumar1947/CAREC-Project/issues/12", number=12, state="closed", state_reason="completed", is_pr=True))
        with self.assertRaises(ValueError):
            completed(12)


if __name__ == "__main__":
    unittest.main()
