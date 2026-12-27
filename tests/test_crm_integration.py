"""Frappe CRM integration tests — cross-agent shared brain."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import crm_integration as crm


class CrmIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_crm_get_info(self):
        info = crm.crm_get_info()
        self.assertEqual(info["name"], "Frappe CRM")
        self.assertEqual(info["license"], "AGPL-3.0")
        self.assertIn("frappe/crm", info["repo"])
        self.assertIsInstance(info["capabilities"], list)
        self.assertTrue(len(info["capabilities"]) > 0)

    def test_is_crm_available(self):
        self.assertTrue(crm.is_crm_available())

    def test_crm_memory_add_and_search(self):
        import time
        res = crm.crm_memory_add(
            "Frappe CRM test record " + str(time.time()),
            namespace="crm_test")
        self.assertIsInstance(res, str)
        rows = crm.crm_memory_search(
            "Frappe CRM", namespace="crm_test", k=2)
        self.assertIsInstance(rows, list)

    def test_crm_record_output(self):
        crm.crm_record_output("crm-agent", "lead-capture", "test lead added")
        self.assertTrue(True)

    def test_get_integration_singleton(self):
        a = crm.get_integration()
        b = crm.get_integration()
        self.assertIs(a, b)
        self.assertEqual(a.info()["name"], "Frappe CRM")


if __name__ == "__main__":
    unittest.main()
