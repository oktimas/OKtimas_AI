"""Temporal integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import temporal_integration as tm


class TemporalIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_temporal_get_info(self):
        info = tm.temporal_get_info()
        self.assertEqual(info["name"], "Temporal")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("temporalio/temporal", info["repo"])
        self.assertIn("temporalio/sdk-python", info["sdk_repo"])
        self.assertIsNone(info["server_reachable"])
        self.assertTrue(isinstance(info["capabilities"], list))
        self.assertIn("temporal_sdk_execute_workflow", info["capabilities"])

    def test_temporal_memory_add_and_search(self):
        import time
        res = tm.temporal_memory_add(
            "Temporal test entry " + str(time.time()),
            namespace="tm_test")
        self.assertIn("MEMORY", res)
        rows = tm.temporal_memory_search(
            "Temporal", namespace="tm_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
