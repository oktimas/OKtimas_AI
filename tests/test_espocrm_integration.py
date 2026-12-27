"""EspoCRM integration tests — cross-agent shared brain."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import espocrm_integration as espocrm


class EspoCRMIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_espocrm_get_info(self):
        info = espocrm.espocrm_get_info()
        self.assertEqual(info["name"], "EspoCRM")
        self.assertEqual(info["license"], "AGPL-3.0")
        self.assertIn("espocrm/espocrm", info["repo"])
        self.assertIsInstance(info["capabilities"], list)
        self.assertTrue(len(info["capabilities"]) > 0)

    def test_is_espocrm_available(self):
        self.assertTrue(espocrm.is_espocrm_available())

    def test_espocrm_memory_add_and_search(self):
        import time
        res = espocrm.espocrm_memory_add(
            "EspoCRM test record " + str(time.time()),
            namespace="espocrm_test")
        self.assertIsInstance(res, str)
        rows = espocrm.espocrm_memory_search(
            "EspoCRM", namespace="espocrm_test", k=2)
        self.assertIsInstance(rows, list)

    def test_espocrm_record_output(self):
        espocrm.espocrm_record_output("espocrm-agent", "lead-capture", "test lead added")
        self.assertTrue(True)

    def test_get_espocrm_integration_singleton(self):
        a = espocrm.get_espocrm_integration()
        b = espocrm.get_espocrm_integration()
        self.assertIs(a, b)
        self.assertEqual(a.info()["name"], "EspoCRM")


if __name__ == "__main__":
    unittest.main()
