"""Flowise integration tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import flowise_integration as flowise


class FlowiseIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = flowise._FLOWISE_AVAILABLE

    def tearDown(self):
        flowise._FLOWISE_AVAILABLE = self._orig_available

    def test_not_available_by_default(self):
        flowise._FLOWISE_AVAILABLE = False
        self.assertFalse(flowise.is_flowise_available())

    def test_get_info_returns_dict(self):
        info = flowise.flowise_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "Flowise")
        self.assertEqual(info["repo"], "https://github.com/FlowiseAI/Flowise")
        self.assertEqual(info["license"], "Apache-2.0 core + enterprise/commercial exclusions")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_create_workflow_none_when_unavailable(self):
        flowise._FLOWISE_AVAILABLE = False
        result = flowise.create_flowise_workflow("test")
        self.assertIsNone(result)

    def test_memory_add_search_works(self):
        result = flowise.flowise_memory_add("Flowise test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = flowise.flowise_memory_search("Flowise test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        info = flowise.flowise_get_info()
        caps = info["capabilities"]
        self.assertIn("is_flowise_available", caps)
        self.assertNotIn("create_flowise_workflow", caps)
        self.assertIn("flowise_memory_add", caps)
        self.assertIn("flowise_memory_search", caps)


if __name__ == "__main__":
    unittest.main()