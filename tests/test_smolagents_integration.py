"""smolagents integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import smolagents_integration as sm


class SmolagentsIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_smolagents_get_info(self):
        info = sm.smolagents_get_info()
        self.assertEqual(info["name"], "smolagents")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("huggingface/smolagents", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_smolagents_memory_add_and_search(self):
        import time
        res = sm.smolagents_memory_add(
            "smolagents test entry " + str(time.time()),
            namespace="sm_test")
        self.assertIn("MEMORY", res)
        rows = sm.smolagents_memory_search(
            "smolagents", namespace="sm_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
