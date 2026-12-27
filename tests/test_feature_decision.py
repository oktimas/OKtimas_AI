"""Feature decision layer tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import feature_decision as rd


class RepoDecisionTests(unittest.TestCase):
    def test_normalize_task(self):
        self.assertEqual(rd._normalize_task("blog writing"), "content")
        self.assertEqual(rd._normalize_task("etl pipeline"), "pipeline")
        self.assertEqual(rd._normalize_task("chatbot help"), "support")
        self.assertEqual(rd._normalize_task(""), "content")

    def test_autogen_penalized_for_production(self):
        r = rd.repo_score("autogen", "production pipeline")
        self.assertIn("AVOID", r)
        self.assertIn("ARCHIVED", r)

    def test_langgraph_best_for_state(self):
        r = rd.repo_score("langgraph", "complex state graph")
        self.assertIn("FIT", r)
        self.assertNotIn("AVOID", r)

    def test_compare_ranks_and_recommends(self):
        r = rd.repo_compare("customer support bot")
        self.assertIn("mem0", r)
        self.assertIn("RECOMMENDATION", r)

    def test_unknown_repo(self):
        self.assertIn("❌", rd.repo_score("nosuchrepo", "content"))

    def test_dispatcher(self):
        self.assertIsNone(rd.handle_repo_command("aos hire z"))
        self.assertIn("feature commands", rd.handle_repo_command("feature bogus"))


if __name__ == "__main__":
    unittest.main()
