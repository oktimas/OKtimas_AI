"""Haystack integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import haystack_integration as hs


class HaystackIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_haystack_get_info(self):
        info = hs.haystack_get_info()
        self.assertEqual(info["name"], "Haystack")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertIn("deepset-ai/haystack", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_haystack_memory_add_and_search(self):
        import time
        res = hs.haystack_memory_add(
            "Haystack test entry " + str(time.time()),
            namespace="hs_test")
        self.assertIn("MEMORY", res)
        rows = hs.haystack_memory_search(
            "Haystack", namespace="hs_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
