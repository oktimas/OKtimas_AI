"""Qdrant integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import qdrant_integration as qd


class QdrantIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_qdrant_get_info(self):
        info = qd.qdrant_get_info()
        self.assertEqual(info["name"], "Qdrant")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("qdrant/qdrant", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_qdrant_memory_add_and_search(self):
        import time
        res = qd.qdrant_memory_add(
            "Qdrant test entry " + str(time.time()),
            namespace="qd_test")
        self.assertIn("MEMORY", res)
        rows = qd.qdrant_memory_search(
            "Qdrant", namespace="qd_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
