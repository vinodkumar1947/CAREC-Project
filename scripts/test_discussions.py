import unittest
from sync_discussions import feed


class DiscussionTests(unittest.TestCase):
    def test_pins_and_latest(self):
        def node(number):
            return dict(number=number, title="Post", bodyText="First paragraph\nMore",
                        updatedAt="2026-12-16T16:45:34Z", category={"name": "General"},
                        comments={"totalCount": 2})

        repo = {"pinnedDiscussions": {"nodes": [{"discussion": node(7)}, {"discussion": node(86)}]},
                "discussions": {"nodes": [node(n) for n in (86, 7, 2, 2, 3, 4, 5, 6, 8)]}}
        result = feed(repo)
        self.assertEqual([p["number"] for p in result["pinned"]], [86, 7])
        self.assertEqual(result["pinned"][0]["preview"], "First paragraph")
        self.assertEqual([p["number"] for p in result["latest"]], [2, 3, 4, 5, 6])
        self.assertEqual(result["latest"][0]["comments"], 2)
        repo["pinnedDiscussions"]["nodes"] = []
        self.assertEqual(feed(repo)["latest"][0]["number"], 86)
        repo["discussions"]["nodes"] = []
        self.assertEqual(feed(repo), {"pinned": [], "latest": []})


if __name__ == "__main__":
    unittest.main()
