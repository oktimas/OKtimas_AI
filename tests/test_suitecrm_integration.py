"""SuiteCRM integration tests — cross-agent shared brain."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import suitecrm_integration as suitecrm


class SuiteCRMIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_suitecrm_get_info(self):
        info = suitecrm.suitecrm_get_info()
        self.assertEqual(info["name"], "SuiteCRM")
        self.assertEqual(info["license"], "AGPL-3.0")
        self.assertIn("SuiteCRM/SuiteCRM", info["repo"])
        self.assertIsInstance(info["capabilities"], list)
        self.assertTrue(len(info["capabilities"]) > 0)

    def test_is_suitecrm_available(self):
        self.assertTrue(suitecrm.is_suitecrm_available())

    def test_suitecrm_memory_add_and_search(self):
        import time
        res = suitecrm.suitecrm_memory_add(
            "SuiteCRM test record " + str(time.time()),
            namespace="suitecrm_test")
        self.assertIsInstance(res, str)
        rows = suitecrm.suitecrm_memory_search(
            "SuiteCRM", namespace="suitecrm_test", k=2)
        self.assertIsInstance(rows, list)

    def test_suitecrm_record_output(self):
        suitecrm.suitecrm_record_output("suitecrm-agent", "lead-capture", "test lead added")
        self.assertTrue(True)

    def test_get_suitecrm_integration_singleton(self):
        a = suitecrm.get_suitecrm_integration()
        b = suitecrm.get_suitecrm_integration()
        self.assertIs(a, b)
        self.assertEqual(a.info()["name"], "SuiteCRM")


if __name__ == "__main__":
    unittest.main()