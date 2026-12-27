"""Arize Phoenix integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import arize_phoenix_integration as ap


class ArizePhoenixIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_arize_phoenix_get_info(self):
        info = ap.arize_phoenix_get_info()
        self.assertEqual(info["name"], "Arize Phoenix")
        self.assertEqual(info["license"], "Elastic-2.0")
        self.assertIn("Arize-ai/phoenix", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_arize_phoenix_memory_add_and_search(self):
        import time
        res = ap.arize_phoenix_memory_add(
            "Arize Phoenix test entry " + str(time.time()),
            namespace="ap_test")
        self.assertIn("MEMORY", res)
        rows = ap.arize_phoenix_memory_search(
            "Arize Phoenix", namespace="ap_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
