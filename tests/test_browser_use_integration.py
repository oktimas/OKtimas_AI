"""browser-use integration tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import browser_use_integration as browser_use


class BrowserUseIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = browser_use._BROWSER_USE_AVAILABLE

    def tearDown(self):
        browser_use._BROWSER_USE_AVAILABLE = self._orig_available

    def test_not_available_by_default(self):
        browser_use._BROWSER_USE_AVAILABLE = False
        self.assertFalse(browser_use.is_browser_use_available())

    def test_get_info_returns_dict(self):
        info = browser_use.browser_use_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "browser-use")
        self.assertEqual(info["repo"], "https://github.com/browser-use/browser-use")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_create_browser_session_none_when_unavailable(self):
        browser_use._BROWSER_USE_AVAILABLE = False
        result = browser_use.create_browser_session("https://example.com")
        self.assertIsNone(result)

    def test_memory_add_search_works(self):
        result = browser_use.browser_use_memory_add("browser-use test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = browser_use.browser_use_memory_search("browser-use test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        info = browser_use.browser_use_get_info()
        caps = info["capabilities"]
        self.assertIn("is_browser_use_available", caps)
        self.assertIn("create_browser_session", caps)
        self.assertIn("browser_use_memory_add", caps)
        self.assertIn("browser_use_memory_search", caps)


if __name__ == "__main__":
    unittest.main()