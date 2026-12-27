"""FastAPI integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import fastapi_integration as fa


class FastAPIIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_fastapi_get_info(self):
        info = fa.fastapi_get_info()
        self.assertEqual(info["name"], "FastAPI")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("fastapi/fastapi", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_fastapi_memory_add_and_search(self):
        import time
        res = fa.fastapi_memory_add(
            "FastAPI test entry " + str(time.time()),
            namespace="fa_test")
        self.assertIn("MEMORY", res)
        rows = fa.fastapi_memory_search(
            "FastAPI", namespace="fa_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
