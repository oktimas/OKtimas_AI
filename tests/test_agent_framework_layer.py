"""Microsoft Agent Framework layer tests — agents, abilities, run loop."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import agent_framework_layer as af


class AkfCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        # isolate state file per-test (shared file caused cross-test bleed)
        self._orig_state = af.STATE_FILE
        af.STATE_FILE = os.path.join(self.tmp.name, "akf_state.json")
        self.addCleanup(self._restore)

    def _restore(self):
        af.STATE_FILE = self._orig_state

    def _restore(self):
        pass

    def _reset(self):
        af._save({"agents": {}, "abilities": {}, "memory": []})


class AgentTests(AkfCase):
    def test_add_and_list(self):
        self._reset()
        out = af.agent_add("coder", "gpt-4o", "You are a coder.")
        self.assertIn("registered", out)
        out = af.agent_list()
        self.assertIn("coder", out)

    def test_remove(self):
        self._reset()
        af.agent_add("xx", "model-x", "purpose prompt")
        out = af.agent_remove("xx")
        self.assertIn("remove", out.lower())


class AbilityTests(AkfCase):
    def test_add_and_list(self):
        self._reset()
        out = af.ability_add("fetch", "Fetch a page", "url")
        self.assertIn("registered", out)
        out = af.abilities_list()
        self.assertIn("fetch", out)

    def test_remove(self):
        self._reset()
        af.ability_add("xx", "demo ability", "arg")
        out = af.ability_remove("xx")
        self.assertIn("remove", out.lower())


class RunTests(AkfCase):
    def test_run_unknown_agent(self):
        self._reset()
        out = af.run("ghost", "do the task please")
        self.assertIn("nahi mila", out)


class MemoryTests(AkfCase):
    def test_add_and_show(self):
        self._reset()
        out = af.memory_add("user", "hello")
        self.assertIn("+1", out)
        out = af.memory_show(5)
        self.assertIn("hello", out)

    def test_clear(self):
        self._reset()
        af.memory_add("user", "a")
        out = af.memory_clear()
        self.assertIn("Cleared", out)
