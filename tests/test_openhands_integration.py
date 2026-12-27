"""OpenHands integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import openhands_integration as oh


class OpenHandsIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_openhands_get_info(self):
        info = oh.openhands_get_info()
        self.assertEqual(info["name"], "OpenHands")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("OpenHands/OpenHands", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_openhands_memory_add_and_search(self):
        import time
        res = oh.openhands_memory_add(
            "OpenHands test entry " + str(time.time()),
            namespace="oh_test")
        self.assertIn("MEMORY", res)
        rows = oh.openhands_memory_search(
            "OpenHands", namespace="oh_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
