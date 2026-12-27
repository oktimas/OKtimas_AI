"""Dify integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import dify_integration as dy


class DifyIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_dify_get_info(self):
        info = dy.dify_get_info()
        self.assertEqual(info["name"], "Dify")
        self.assertEqual(info["license"], "modified Apache-2.0 + commercial conditions")
        self.assertIn("langgenius/dify", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_dify_memory_add_and_search(self):
        import time
        res = dy.dify_memory_add(
            "Dify test entry " + str(time.time()),
            namespace="dy_test")
        self.assertIn("MEMORY", res)
        rows = dy.dify_memory_search(
            "Dify", namespace="dy_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
