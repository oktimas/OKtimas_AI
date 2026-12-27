"""A2A integration tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import a2a_integration as a2a


class A2AIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = a2a._A2A_AVAILABLE

    def tearDown(self):
        a2a._A2A_AVAILABLE = self._orig_available

    def test_not_available_by_default(self):
        a2a._A2A_AVAILABLE = False
        self.assertFalse(a2a.is_a2a_available())

    def test_get_info_returns_dict(self):
        info = a2a.a2a_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "A2A")
        self.assertEqual(info["repo"], "https://github.com/google/A2A")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_memory_add_search_works(self):
        result = a2a.a2a_memory_add("A2A test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = a2a.a2a_memory_search("A2A test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        info = a2a.a2a_get_info()
        caps = info["capabilities"]
        self.assertIn("is_a2a_available", caps)
        self.assertIn("a2a_memory_add", caps)
        self.assertIn("a2a_memory_search", caps)


if __name__ == "__main__":
    unittest.main()