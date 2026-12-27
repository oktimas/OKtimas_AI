"""OpenAI Cookbook integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import openai_cookbook_integration as oc


class OpenAICookbookIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_openai_cookbook_get_info(self):
        info = oc.openai_cookbook_get_info()
        self.assertEqual(info["name"], "OpenAI Cookbook")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("openai/openai-cookbook", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_openai_cookbook_memory_add_and_search(self):
        import time
        res = oc.openai_cookbook_memory_add(
            "OpenAI Cookbook test entry " + str(time.time()),
            namespace="oc_test")
        self.assertIn("MEMORY", res)
        rows = oc.openai_cookbook_memory_search(
            "OpenAI Cookbook", namespace="oc_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
