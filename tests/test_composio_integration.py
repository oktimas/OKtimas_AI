"""Composio integration tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import composio_integration as composio


class ComposioIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = composio._COMPOSIO_AVAILABLE

    def tearDown(self):
        composio._COMPOSIO_AVAILABLE = self._orig_available

    def test_not_available_by_default(self):
        composio._COMPOSIO_AVAILABLE = False
        self.assertFalse(composio.is_composio_available())

    def test_get_info_returns_dict(self):
        info = composio.composio_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "Composio")
        self.assertEqual(info["repo"], "https://github.com/ComposioHQ/composio")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_memory_add_search_works(self):
        result = composio.composio_memory_add("Composio test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = composio.composio_memory_search("Composio test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        info = composio.composio_get_info()
        caps = info["capabilities"]
        self.assertIn("is_composio_available", caps)
        self.assertIn("composio_memory_add", caps)
        self.assertIn("composio_memory_search", caps)


if __name__ == "__main__":
    unittest.main()