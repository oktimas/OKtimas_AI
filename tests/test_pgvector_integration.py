"""pgvector integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import pgvector_integration as pv


class PgvectorIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_pgvector_get_info(self):
        info = pv.pgvector_get_info()
        self.assertEqual(info["name"], "pgvector")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("pgvector/pgvector", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_pgvector_memory_add_and_search(self):
        import time
        res = pv.pgvector_memory_add(
            "pgvector test entry " + str(time.time()),
            namespace="pv_test")
        self.assertIn("MEMORY", res)
        rows = pv.pgvector_memory_search(
            "pgvector", namespace="pv_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
