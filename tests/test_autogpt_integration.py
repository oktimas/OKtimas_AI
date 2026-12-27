"""AutoGPT integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import autogpt_integration as ag


class AutoGPTIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_autogpt_get_info(self):
        info = ag.autogpt_get_info()
        self.assertEqual(info["name"], "AutoGPT")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("Significant-Gravitas/AutoGPT", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_autogpt_memory_add_and_search(self):
        import time
        res = ag.autogpt_memory_add(
            "AutoGPT test entry " + str(time.time()),
            namespace="ag_test")
        self.assertIn("MEMORY", res)
        rows = ag.autogpt_memory_search(
            "AutoGPT", namespace="ag_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
