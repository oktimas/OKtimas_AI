"""Microsoft Agent Framework integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import agent_framework_integration as af


class AgentFrameworkIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_is_agent_framework_available(self):
        self.assertIsInstance(af.is_agent_framework_available(), bool)

    def test_agent_framework_get_info(self):
        info = af.agent_framework_get_info()
        self.assertEqual(info["name"], "Microsoft Agent Framework")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("microsoft/agent-framework", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_agent_framework_memory_add_and_search(self):
        import time
        res = af.agent_framework_memory_add(
            "Agent Framework test entry " + str(time.time()), namespace="aftest")
        self.assertIn("MEMORY", res)
        rows = af.agent_framework_memory_search("Agent Framework", namespace="aftest", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
