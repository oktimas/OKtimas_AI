"""Microsoft AI Agents for Beginners integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import ms_ai_agents_beginners_integration as msab


class MSAIAgentsBeginnersIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_ms_ai_agents_beginners_get_info(self):
        info = msab.ms_ai_agents_beginners_get_info()
        self.assertEqual(info["name"], "Microsoft AI Agents for Beginners")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("microsoft/ai-agents-for-beginners", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_ms_ai_agents_beginners_memory_add_and_search(self):
        import time
        res = msab.ms_ai_agents_beginners_memory_add(
            "MS AI Agents Beginners test entry " + str(time.time()),
            namespace="msab_test")
        self.assertIn("MEMORY", res)
        rows = msab.ms_ai_agents_beginners_memory_search(
            "MS AI Agents Beginners", namespace="msab_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
