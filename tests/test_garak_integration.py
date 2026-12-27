"""Garak integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import garak_integration as gk


class GarakIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_garak_get_info(self):
        info = gk.garak_get_info()
        self.assertEqual(info["name"], "Garak")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertIn("NVIDIA/garak", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_garak_memory_add_and_search(self):
        import time
        res = gk.garak_memory_add(
            "Garak test entry " + str(time.time()),
            namespace="gk_test")
        self.assertIn("MEMORY", res)
        rows = gk.garak_memory_search(
            "Garak", namespace="gk_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
