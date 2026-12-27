"""Batch2 new layers smoke tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class Batch2LayersSmokeTests(unittest.TestCase):
    def test_oai_agents(self):
        from brain import openai_agents_layer as L
        self.assertEqual(L.oai_agents_get_info()["name"], "OpenAI Agents SDK")
        self.assertIn("agent", L.agent_add("a1", "be helpful"))
        self.assertIn("handoff", L.handoff("a1", "a2"))
        self.assertIn("Run", L.run_agent("a1", "hi"))
        self.assertIsNone(L.handle_openai_agents("foo bar"))
        self.assertIn("OAI AGENTS", L.handle_openai_agents("oaiagents check"))

    def test_cline(self):
        from brain import cline_layer as L
        self.assertEqual(L.cline_get_info()["name"], "Cline")
        self.assertIn("session", L.session_create("s1"))
        self.assertIn("task", L.task_add("s1", "fix bug"))
        self.assertIn("edit recorded", L.edit_file("s1", "a.py", "change"))
        self.assertIsNone(L.handle_cline("foo bar"))
        self.assertIn("CLINE", L.handle_cline("cline check"))

    def test_autogpt(self):
        from brain import autogpt_layer as L
        self.assertEqual(L.autogpt_get_info()["name"], "AutoGPT")
        self.assertIn("goal set", L.goal_set("build empire"))
        self.assertIn("task added", L.task_add("do x"))
        self.assertIn("run", L.run_loop().lower())
        self.assertIsNone(L.handle_autogpt("foo bar"))
        self.assertIn("AUTOGPT", L.handle_autogpt("autogpt check"))

    def test_composio(self):
        from brain import composio_layer as L
        self.assertEqual(L.composio_get_info()["name"], "Composio")
        self.assertIn("apps", L.app_list())
        self.assertIn("connection added", L.connection_add("github", "acct1"))
        self.assertIn("Executed", L.execute("github", "create", "x"))
        self.assertIsNone(L.handle_composio("foo bar"))
        self.assertIn("COMPOSIO", L.handle_composio("composio check"))

    def test_open_interpreter(self):
        from brain import open_interpreter_layer as L
        self.assertEqual(L.oi_get_info()["name"], "Open Interpreter")
        self.assertIn("assistant", L.chat("hello"))
        self.assertIn("Executed", L.run_code("python", "print(1)"))
        self.assertIsNone(L.handle_open_interpreter("foo bar"))
        self.assertIn("OPEN INTERPRETER", L.handle_open_interpreter("oi check"))


if __name__ == "__main__":
    unittest.main()
