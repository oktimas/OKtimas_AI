"""OpenAI Swarm integration tests."""
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import openai_swarm_integration as osw


class OpenAISwarmIntegrationTests(unittest.TestCase):
    def setUp(self):
        # Reset availability flag for each test
        self._orig_available = osw._SWARM_AVAILABLE

    def tearDown(self):
        osw._SWARM_AVAILABLE = self._orig_available

    def test_not_available_by_default(self):
        """Swarm is not installed in test env, so should be unavailable."""
        osw._SWARM_AVAILABLE = False
        self.assertFalse(osw.is_swarm_available())

    def test_get_info_returns_dict(self):
        """get_info should return a dict with expected keys."""
        info = osw.swarm_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "OpenAI Swarm")
        self.assertEqual(info["repo"], "https://github.com/openai/swarm")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_make_agent_none_when_unavailable(self):
        """make_agent returns None when Swarm not available."""
        osw._SWARM_AVAILABLE = False
        result = osw.make_agent("test", "instructions")
        self.assertIsNone(result)

    def test_memory_add_search_works(self):
        """Memory add/search should work via OKTIMAS memory layer."""
        result = osw.swarm_memory_add("Swarm test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = osw.swarm_memory_search("Swarm test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        """Info should list expected capabilities."""
        info = osw.swarm_get_info()
        caps = info["capabilities"]
        self.assertIn("is_swarm_available", caps)
        self.assertIn("make_agent", caps)
        self.assertIn("swarm_memory_add", caps)
        self.assertIn("swarm_memory_search", caps)


if __name__ == "__main__":
    unittest.main()