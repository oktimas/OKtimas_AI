"""Open WebUI integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import open_webui_integration as ow


class OpenWebUIIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_open_webui_get_info(self):
        info = ow.open_webui_get_info()
        self.assertEqual(info["name"], "Open WebUI")
        self.assertEqual(info["license"], "BSD-3-Clause")
        self.assertIn("open-webui/open-webui", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_open_webui_memory_add_and_search(self):
        import time
        res = ow.open_webui_memory_add(
            "Open WebUI test entry " + str(time.time()),
            namespace="ow_test")
        self.assertIn("MEMORY", res)
        rows = ow.open_webui_memory_search(
            "Open WebUI", namespace="ow_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
