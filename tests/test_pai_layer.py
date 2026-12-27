"""Pydantic AI layer tests — agents, tools, run loop, memory."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import pai_layer as pai


class PAICase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        self._saved = {k: os.environ.get(k) for k in ()}
        self.addCleanup(pai._save, pai._load())

    def _restore(self):
        pass

    def _reset(self):
        pai._save({"agents": {}, "tools": {}, "memory": []})


class AgentTests(PAICase):
    def test_add_and_list(self):
        self._reset()
        out = pai.agent_add("coder", "gpt-4o", "You are a coder.")
        self.assertIn("set on model", out)
        out = pai.agent_list()
        self.assertIn("coder", out)

    def test_remove(self):
        self._reset()
        pai.agent_add("x", "m", "p")
        out = pai.agent_remove("x")
        self.assertIn("removed", out)


class ToolTests(PAICase):
    def test_add_and_list(self):
        self._reset()
        out = pai.tool_add("fetch", "Fetch a page", "url")
        self.assertIn("registered", out)
        out = pai.tools_list()
        self.assertIn("fetch", out)

    def test_remove(self):
        self._reset()
        pai.tool_add("x", "d", "a")
        out = pai.tool_remove("x")
        self.assertIn("removed", out)


class RunTests(PAICase):
    def test_run_unknown_agent(self):
        self._reset()
        out = pai.run("ghost", "hi")
        self.assertIn("nahi mila", out)


class MemoryTests(PAICase):
    def test_add_and_show(self):
        self._reset()
        out = pai.memory_add("user", "hello")
        self.assertIn("+1", out)
        out = pai.memory_show(5)
        self.assertIn("hello", out)

    def test_clear(self):
        self._reset()
        pai.memory_add("user", "a")
        out = pai.memory_clear()
        self.assertIn("Cleared", out)
