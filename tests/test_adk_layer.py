"""Google ADK pattern layer tests."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import adk_layer as adk


class FlowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(adk, "STATE_FILE",
                         str(Path(self.tmp.name) / "adk.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_build_flow(self):
        r = adk.build_flow("research", "gather -> analyze -> report")
        self.assertIn("START → gather → analyze → report → END", r)
        self.assertIn("research", adk._load()["flows"])

    def test_build_requires_two_agents(self):
        self.assertIn("❌", adk.build_flow("bad", "only-one"))
        self.assertIn("❌", adk.build_flow("bad", ""))

    def test_build_rejects_bad_names(self):
        self.assertIn("❌", adk.build_flow("ok", "valid -> bad name!!"))

    def test_run_chain_passes_output(self):
        adk.build_flow("chain", "gather -> analyze")
        captured = []

        def fake_ask(prompt):
            captured.append(prompt)
            return f"OUTPUT-{len(captured)}"

        with patch("brain.universal_llm.universal_llm",
                   create=True) as m:
            m.ask = staticmethod(fake_ask)
            r = adk.run_flow("chain", "start data")
        self.assertIn("OUTPUT-2", r)   # 2nd agent got 1st's output
        self.assertIn("start data", captured[0])
        self.assertIn("OUTPUT-1", captured[1])   # chain!

    def test_run_unknown_flow(self):
        self.assertIn("❌", adk.run_flow("missing", "x"))

    def test_task_delegation_recorded(self):
        adk.build_flow("tracked", "a -> b")
        with patch("brain.universal_llm.universal_llm",
                   create=True) as m:
            m.ask = staticmethod(lambda p: "out")
            adk.run_flow("tracked", "input")
        tasks = adk._load()["tasks"]
        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[0]["status"], "completed")

    def test_dispatcher(self):
        self.assertIsNone(adk.handle_adk_command("aos hire z"))
        self.assertIn("adk commands", adk.handle_adk_command("adk bogus"))


if __name__ == "__main__":
    unittest.main()
