"""Casbin integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import casbin_integration as cb


class CasbinIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_casbin_get_info(self):
        info = cb.casbin_get_info()
        self.assertEqual(info["name"], "Casbin")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertIn("apache/casbin", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_casbin_memory_add_and_search(self):
        import time
        res = cb.casbin_memory_add(
            "Casbin test entry " + str(time.time()),
            namespace="cb_test")
        self.assertIn("MEMORY", res)
        rows = cb.casbin_memory_search(
            "Casbin", namespace="cb_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
