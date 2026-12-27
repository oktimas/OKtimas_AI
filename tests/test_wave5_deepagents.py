"""Wave-5 deepagents layer tests — harness + failover logic."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.deep_agents_layer import is_available, build_deep_agent, deep_run


class DeepAgentsTests(unittest.TestCase):
    def test_available(self):
        self.assertTrue(is_available())

    def test_harness_builds(self):
        agent = build_deep_agent("test prompt")
        self.assertEqual(type(agent).__name__, "CompiledStateGraph")

    def test_graceful_no_keys(self):
        # provider failover chalta rahega; crash kabhi nahi (🤖 ya ❌ —
        # dono acceptable: harness always responds, never raises)
        out = deep_run("structure test")
        self.assertTrue(out.startswith(("🤖", "❌")))


if __name__ == "__main__":
    unittest.main()
