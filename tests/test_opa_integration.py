"""Open Policy Agent (OPA) integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import opa_integration as opa_mod


class OPAIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_opa_get_info(self):
        info = opa_mod.opa_get_info()
        self.assertEqual(info["name"], "Open Policy Agent (OPA)")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertIn("open-policy-agent/opa", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_opa_memory_add_and_search(self):
        import time
        res = opa_mod.opa_memory_add(
            "OPA test entry " + str(time.time()),
            namespace="opa_test")
        self.assertIn("MEMORY", res)
        rows = opa_mod.opa_memory_search(
            "OPA", namespace="opa_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
