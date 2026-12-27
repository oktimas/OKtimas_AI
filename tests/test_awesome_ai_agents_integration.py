"""Awesome AI Agents integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import awesome_ai_agents_integration as aw


class AwesomeAIAgentsIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_awesome_ai_agents_get_info(self):
        info = aw.awesome_ai_agents_get_info()
        self.assertEqual(info["name"], "Awesome AI Agents")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("e2b-dev/awesome-ai-agents", info["repo"])

    def test_list_ai_agents(self):
        agents = aw.list_ai_agents()
        self.assertIsInstance(agents, list)
        self.assertTrue(len(agents) > 0)

    def test_awesome_ai_agents_memory_add_and_search(self):
        import time
        res = aw.awesome_ai_agents_memory_add(
            "Awesome AI Agents test " + str(time.time()),
            namespace="aw_test")
        self.assertIn("MEMORY", res)
        rows = aw.awesome_ai_agents_memory_search(
            "Awesome", namespace="aw_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
