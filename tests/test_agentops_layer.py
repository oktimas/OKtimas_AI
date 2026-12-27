"""AgentOps layer smoke tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class AgentOpsLayerSmokeTests(unittest.TestCase):
    def test_agentops(self):
        from brain import agentops_layer as L
        self.assertEqual(L.agentops_get_info()["name"], "AgentOps")
        self.assertIn("session", L.session_start("s1"))
        self.assertIn("event", L.event("s1", "start"))
        self.assertIn("LLM call", L.llm_call("s1", "gpt-4", "100"))
        self.assertIn("tool", L.tool_call("s1", "search", "ok"))
        self.assertIn("cost", L.cost("s1").lower())
        self.assertIsNone(L.handle_agentops("foo bar"))
        self.assertIn("AGENTOPS", L.handle_agentops("agentops check"))


if __name__ == "__main__":
    unittest.main()
