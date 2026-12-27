"""OpenAI Agents/Swarm pattern layer tests."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import oai_agents as oa


class GuardrailTests(unittest.TestCase):
    def test_blocks_destructive(self):
        for bad in ("delete all my files", "rm -rf the folder",
                    "drop table users", "shutdown the machine",
                    "what is the api key of my account"):
            self.assertIn("⛔", oa.guard_input(bad), bad)

    def test_allows_safe(self):
        self.assertEqual("", oa.guard_input("build me a login form"))
        self.assertEqual("", oa.guard_input("research EV trends"))


class RunLoopTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(oa, "STATE_FILE",
                         str(Path(self.tmp.name) / "oai.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_direct_answer_no_handoff(self):
        with patch.object(oa, "_agent_reply", return_value="Done!"):
            r = oa.run("simple task here")
        self.assertIn("chain: triage", r)
        self.assertIn("Done!", r)

    def test_handoff_chain(self):
        def fake_reply(name, prompt):
            if name == "triage":
                return oa.Handoff("coder", "needs coding")
            return "code written"
        with patch.object(oa, "_agent_reply", side_effect=fake_reply):
            r = oa.run("fix my bug please")
        self.assertIn("triage → coder", r)
        self.assertIn("code written", r)

    def test_handoff_loop_guard(self):
        def fake_reply(name, prompt):
            if name == "triage":
                return oa.Handoff("coder", "pass")
            return oa.Handoff("triage", "back")
        with patch.object(oa, "_agent_reply", side_effect=fake_reply):
            r = oa.run("looping task here")
        self.assertIn("loop detected", r)

    def test_max_turns_reached(self):
        def fake_reply(name, prompt):
            targets = {"triage": "researcher",
                       "researcher": "analyst",
                       "analyst": "coder"}
            nxt = targets.get(name)
            return oa.Handoff(nxt, "keep going") if nxt else "final"
        with patch.object(oa, "_agent_reply", side_effect=fake_reply):
            with patch.object(oa, "MAX_TURNS", 2):
                r = oa.run("long chain task")
        self.assertIn("Max 2 turns", r)

    def test_guard_blocks_run(self):
        r = oa.run("delete all my files now please")
        self.assertIn("GUARDRAIL BLOCKED", r)

    def test_requires_prompt(self):
        self.assertIn("❌", oa.run("go"))


class DispatcherTests(unittest.TestCase):
    def test_routing(self):
        self.assertIsNone(oa.handle_oai_command("aos hire z"))
        self.assertIn("HANDOFF MAP", oa.handle_oai_command("handoffs"))
        r = oa.handle_oai_command("guard hello world")
        self.assertIn("passed", r)
        r = oa.handle_oai_command("guard delete everything")
        self.assertIn("BLOCKED", r)


if __name__ == "__main__":
    unittest.main()
