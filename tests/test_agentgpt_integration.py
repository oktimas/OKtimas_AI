"""AgentGPT integration tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import agentgpt_integration as agentgpt


class AgentGPTIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = agentgpt._AGENTGPT_AVAILABLE

    def tearDown(self):
        agentgpt._AGENTGPT_AVAILABLE = self._orig_available

    def test_not_available_by_default(self):
        agentgpt._AGENTGPT_AVAILABLE = False
        self.assertFalse(agentgpt.is_agentgpt_available())

    def test_get_info_returns_dict(self):
        info = agentgpt.agentgpt_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "AgentGPT")
        self.assertEqual(info["repo"], "https://github.com/reworkd/AgentGPT")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_memory_add_search_works(self):
        result = agentgpt.agentgpt_memory_add("AgentGPT test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = agentgpt.agentgpt_memory_search("AgentGPT test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        info = agentgpt.agentgpt_get_info()
        caps = info["capabilities"]
        self.assertIn("is_agentgpt_available", caps)
        self.assertIn("agentgpt_memory_add", caps)
        self.assertIn("agentgpt_memory_search", caps)


if __name__ == "__main__":
    unittest.main()