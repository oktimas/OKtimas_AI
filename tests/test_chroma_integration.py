"""Chroma integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import chroma_integration as ch


class ChromaIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_chroma_get_info(self):
        info = ch.chroma_get_info()
        self.assertEqual(info["name"], "Chroma")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("chroma-core/chroma", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_chroma_memory_add_and_search(self):
        import time
        res = ch.chroma_memory_add(
            "Chroma test entry " + str(time.time()),
            namespace="ch_test")
        self.assertIn("MEMORY", res)
        rows = ch.chroma_memory_search(
            "Chroma", namespace="ch_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
