"""Strands Agents integration tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import strands_agents_integration as strands


class StrandsAgentsIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = strands._STRANDS_AVAILABLE

    def tearDown(self):
        strands._STRANDS_AVAILABLE = self._orig_available

    def test_not_available_by_default(self):
        strands._STRANDS_AVAILABLE = False
        self.assertFalse(strands.is_strands_available())

    def test_get_info_returns_dict(self):
        info = strands.strands_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "Strands Agents")
        self.assertIn("strands", info["repo"].lower())
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_memory_add_search_works(self):
        result = strands.strands_memory_add("Strands test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = strands.strands_memory_search("Strands test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        info = strands.strands_get_info()
        caps = info["capabilities"]
        self.assertIn("is_strands_available", caps)
        self.assertIn("strands_memory_add", caps)
        self.assertIn("strands_memory_search", caps)


if __name__ == "__main__":
    unittest.main()