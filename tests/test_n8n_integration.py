"""n8n integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import n8n_integration as n8


class N8nIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_n8n_get_info(self):
        info = n8.n8n_get_info()
        self.assertEqual(info["name"], "n8n")
        self.assertIn("Sustainable Use License", info["license"])
        self.assertFalse(info["license_compatible"])
        self.assertFalse(info["available"])
        self.assertIn("n8n-io/n8n", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_workflow_creation_does_not_report_mock_success(self):
        with self.assertRaisesRegex(RuntimeError, "not integrated"):
            n8.create_n8n_workflow("should-not-succeed")

    def test_n8n_memory_add_and_search(self):
        import time
        res = n8.n8n_memory_add(
            "n8n test entry " + str(time.time()),
            namespace="n8_test")
        self.assertIn("MEMORY", res)
        rows = n8.n8n_memory_search(
            "n8n", namespace="n8_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
