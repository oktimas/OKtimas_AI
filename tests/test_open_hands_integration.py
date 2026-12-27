"""Tests for OpenHands integration."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import open_hands_integration as open_hands


class OpenHandsIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = open_hands._OPENHANDS_AVAILABLE

    def tearDown(self):
        open_hands._OPENHANDS_AVAILABLE = self._orig_available

    def test_not_available_by_default(self):
        open_hands._OPENHANDS_AVAILABLE = False
        self.assertFalse(open_hands.is_open_hands_available())

    def test_get_info_returns_dict(self):
        info = open_hands.open_hands_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "OpenHands")
        self.assertEqual(info["repo"], "https://github.com/All-Hands-AI/OpenHands")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_create_agent_none_when_unavailable(self):
        open_hands._OPENHANDS_AVAILABLE = False
        result = open_hands.create_open_hands_agent("test task")
        self.assertIsNone(result)

    def test_memory_add_search_works(self):
        result = open_hands.open_hands_memory_add("OpenHands test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = open_hands.open_hands_memory_search("OpenHands test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        info = open_hands.open_hands_get_info()
        caps = info["capabilities"]
        self.assertIn("is_open_hands_available", caps)
        self.assertIn("create_open_hands_agent", caps)
        self.assertIn("open_hands_memory_add", caps)
        self.assertIn("open_hands_memory_search", caps)


if __name__ == "__main__":
    unittest.main()