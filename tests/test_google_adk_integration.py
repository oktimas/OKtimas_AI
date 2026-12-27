"""Google ADK integration tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import google_adk_integration as gadk


class GoogleADKIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = gadk._GOOGLE_ADK_AVAILABLE

    def tearDown(self):
        gadk._GOOGLE_ADK_AVAILABLE = self._orig_available

    def test_not_available_by_default(self):
        gadk._GOOGLE_ADK_AVAILABLE = False
        self.assertFalse(gadk.is_google_adk_available())

    def test_get_info_returns_dict(self):
        info = gadk.google_adk_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "Google ADK")
        self.assertEqual(info["repo"], "https://github.com/google/adk-python")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_create_agent_app_none_when_unavailable(self):
        gadk._GOOGLE_ADK_AVAILABLE = False
        result = gadk.create_agent_app("test")
        self.assertIsNone(result)

    def test_memory_add_search_works(self):
        result = gadk.google_adk_memory_add("ADK test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = gadk.google_adk_memory_search("ADK test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        info = gadk.google_adk_get_info()
        caps = info["capabilities"]
        self.assertIn("is_google_adk_available", caps)
        self.assertIn("create_agent_app", caps)
        self.assertIn("google_adk_memory_add", caps)
        self.assertIn("google_adk_memory_search", caps)


if __name__ == "__main__":
    unittest.main()