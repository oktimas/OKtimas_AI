"""Public benchmark site — honesty + build contract tests.

Ye tests page ko "sach bolne" par majboor karte hain:
- koi placeholder template leak na ho
- hidden tests / task bodies public page mein NA aayein
- har agent jo report mein hai, board par us ke saath ho (koi drop na ho)
- build deterministic ho (same input -> same output)
"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from benchmarks.site import build as site          # noqa: E402


class TestBenchSiteBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = site.collect()
        cls.html = site.render(cls.data)

    def test_placeholders_replaced(self):
        for token in ("__CSS__", "__DATA__", "__JS__"):
            self.assertNotIn(token, self.html)

    def test_html_is_self_contained(self):
        # no network assets: koi external script/link nahi
        self.assertNotIn("<script src=", self.html)
        self.assertNotIn("cdn.", self.html)
        self.assertIn('id="bench-data"', self.html)

    def test_agents_match_report(self):
        names = {a["name"] for a in self.data["agents"]}
        self.assertTrue(names, "board par koi agent nahi")
        for name in names:
            self.assertIn(name, self.html)

    def test_hidden_tests_never_published(self):
        # task bodies, setup files, hidden test source — page mein nahi
        for secret in ("hidden_tests", "test_hidden_", "assertEqual",
                       "fixture_files", "instructions"):
            self.assertNotIn(secret, self.html)

    def test_public_task_metadata_only(self):
        allowed = set(site.PUBLIC_TASK_FIELDS)
        for task in self.data["tasks"]:
            self.assertTrue(set(task) <= allowed, set(task) - allowed)
            self.assertFalse(task.get("private"), "private task public list mein")

    def test_sanity_baselines_tagged(self):
        kinds = {a["name"]: a["kind"] for a in self.data["agents"]}
        for name, kind in kinds.items():
            if "fixture" in name or "slacker" in name:
                self.assertEqual(kind, "sanity")

    def test_render_deterministic(self):
        self.assertEqual(self.html, site.render(site.collect()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
