"""Agno integration tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import agno_integration as agno


class AgnoIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = agno._AGNO_AVAILABLE

    def tearDown(self):
        agno._AGNO_AVAILABLE = self._orig_available

    def test_not_available_by_default(self):
        agno._AGNO_AVAILABLE = False
        self.assertFalse(agno.is_agno_available())

    def test_get_info_returns_dict(self):
        info = agno.agno_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "Agno")
        self.assertEqual(info["repo"], "https://github.com/agno-agi/agno")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_create_agent_none_when_unavailable(self):
        agno._AGNO_AVAILABLE = False
        result = agno.create_agent("gpt-4o-mini")
        self.assertIsNone(result)

    def test_memory_add_search_works(self):
        result = agno.agno_memory_add("Agno test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = agno.agno_memory_search("Agno test")
        self.assertTrue(isinstance(results, (list, str)))

    def test_capabilities_listed(self):
        info = agno.agno_get_info()
        caps = info["capabilities"]
        self.assertIn("is_agno_available", caps)
        self.assertIn("create_agent", caps)
        self.assertIn("agno_memory_add", caps)
        self.assertIn("agno_memory_search", caps)


if __name__ == "__main__":
    unittest.main()