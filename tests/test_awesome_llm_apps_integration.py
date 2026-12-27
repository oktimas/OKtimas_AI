"""Awesome LLM Apps integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import awesome_llm_apps_integration as aw


class AwesomeLLMAppsIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_awesome_llm_apps_get_info(self):
        info = aw.awesome_llm_apps_get_info()
        self.assertEqual(info["name"], "Awesome LLM Apps")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("Shubhamsaboo/awesome-llm-apps", info["repo"])

    def test_list_awesome_llm_apps(self):
        apps = aw.list_awesome_llm_apps()
        self.assertIsInstance(apps, list)
        self.assertTrue(len(apps) > 0)

    def test_awesome_llm_apps_memory_add_and_search(self):
        import time
        res = aw.awesome_llm_apps_memory_add(
            "Awesome LLM Apps test " + str(time.time()),
            namespace="awla_test")
        self.assertIn("MEMORY", res)
        rows = aw.awesome_llm_apps_memory_search(
            "Awesome", namespace="awla_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
