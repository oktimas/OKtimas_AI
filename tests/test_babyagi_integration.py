"""BabyAGI integration tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import babyagi_integration as babyagi


class BabyAGIIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = babyagi._BABYAGI_AVAILABLE

    def tearDown(self):
        babyagi._BABYAGI_AVAILABLE = self._orig_available

    def test_get_info_returns_dict(self):
        info = babyagi.babyagi_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "BabyAGI")
        self.assertEqual(info["repo"], "https://github.com/yoheinakajima/babyagi")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_create_babyagent_task(self):
        result = babyagi.create_babyagent_task("test goal")
        self.assertIsInstance(result, dict)
        self.assertEqual(result["agent"], "babyagi")
        self.assertEqual(result["goal"], "test goal")

    def test_memory_add_search_works(self):
        result = babyagi.babyagi_memory_add("BabyAGI test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = babyagi.babyagi_memory_search("BabyAGI test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        info = babyagi.babyagi_get_info()
        caps = info["capabilities"]
        self.assertIn("is_babyagi_available", caps)
        self.assertIn("create_babyagent_task", caps)
        self.assertIn("babyagi_memory_add", caps)
        self.assertIn("babyagi_memory_search", caps)


if __name__ == "__main__":
    unittest.main()