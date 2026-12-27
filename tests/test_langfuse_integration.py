"""Langfuse integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import langfuse_integration as lf


class LangfuseIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_langfuse_get_info(self):
        info = lf.langfuse_get_info()
        self.assertEqual(info["name"], "Langfuse")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("langfuse/langfuse", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_langfuse_memory_add_and_search(self):
        import time
        res = lf.langfuse_memory_add(
            "Langfuse test entry " + str(time.time()),
            namespace="lf_test")
        self.assertIn("MEMORY", res)
        rows = lf.langfuse_memory_search(
            "Langfuse", namespace="lf_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
