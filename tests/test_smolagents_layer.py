"""smolagents layer tests — agents, tools, code-run loop, memory."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import smolagents_layer as sm


class SmolCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        self._saved = {k: os.environ.get(k) for k in ()}
        self.addCleanup(sm._save, sm._load())

    def _restore(self):
        pass

    def _reset(self):
        sm._save({"agents": {}, "tools": {}, "runs": [], "memory": []})


class AgentTests(SmolCase):
    def test_add_and_list(self):
        self._reset()
        out = sm.agent_add("coder", "gpt-4o", "You are a coder.")
        self.assertIn("registered", out)
        out = sm.agent_list()
        self.assertIn("coder", out)

    def test_remove(self):
        self._reset()
        sm.agent_add("x", "m", "p")
        out = sm.agent_remove("x")
        self.assertIn("removed", out)


class ToolTests(SmolCase):
    def test_add_and_list(self):
        self._reset()
        out = sm.tool_add("fetch", "Fetch a page", "print(1)")
        self.assertIn("registered", out)
        out = sm.tools_list()
        self.assertIn("fetch", out)

    def test_remove(self):
        self._reset()
        sm.tool_add("x", "d", "c")
        out = sm.tool_remove("x")
        self.assertIn("removed", out)


class RunTests(SmolCase):
    def test_run_unknown_agent(self):
        self._reset()
        out = sm.run("ghost", "hi")
        self.assertIn("nahi mila", out)


class MemoryTests(SmolCase):
    def test_add_and_show(self):
        self._reset()
        out = sm.memory_add("user", "hello")
        self.assertIn("+1", out)
        out = sm.memory_show(5)
        self.assertIn("hello", out)

    def test_clear(self):
        self._reset()
        sm.memory_add("user", "a")
        out = sm.memory_clear()
        self.assertIn("Cleared", out)
