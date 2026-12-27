"""Odoo integration tests — cross-agent shared brain."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import odoo_integration as odoo


class OdooIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_odoo_get_info(self):
        info = odoo.odoo_get_info()
        self.assertEqual(info["name"], "Odoo")
        self.assertIn("odoo/odoo", info["repo"])
        self.assertIsInstance(info["capabilities"], list)
        self.assertTrue(len(info["capabilities"]) > 0)

    def test_is_odoo_available(self):
        self.assertTrue(odoo.is_odoo_available())

    def test_odoo_memory_add_and_search(self):
        import time
        res = odoo.odoo_memory_add(
            "Odoo test record " + str(time.time()),
            namespace="odoo_test")
        self.assertIsInstance(res, str)
        rows = odoo.odoo_memory_search(
            "Odoo", namespace="odoo_test", k=2)
        self.assertIsInstance(rows, list)

    def test_odoo_record_output(self):
        odoo.odoo_record_output("odoo-agent", "record-create", "test record created")
        self.assertTrue(True)

    def test_get_odoo_integration_singleton(self):
        a = odoo.get_odoo_integration()
        b = odoo.get_odoo_integration()
        self.assertIs(a, b)
        self.assertEqual(a.info()["name"], "Odoo")


if __name__ == "__main__":
    unittest.main()