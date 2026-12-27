"""OpenAI Agents SDK integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import openai_agents_integration as oa


class OpenAIAgentsIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_openai_agents_get_info(self):
        info = oa.openai_agents_get_info()
        self.assertEqual(info["name"], "OpenAI Agents SDK")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("openai/openai-agents-python", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_openai_agents_memory_add_and_search(self):
        import time
        res = oa.openai_agents_memory_add(
            "OpenAI Agents SDK test entry " + str(time.time()),
            namespace="oa_test")
        self.assertIn("MEMORY", res)
        rows = oa.openai_agents_memory_search(
            "OpenAI Agents SDK", namespace="oa_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
