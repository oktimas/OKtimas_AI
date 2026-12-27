"""OpenHands/Cline pattern — event-driven coding loop tests."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import hands_layer as hl


class HandsLoopTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(hl, "STATE_FILE",
                         str(Path(self.tmp.name) / "hands.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_run_dry_run_default(self):
        with patch("brain.hands_layer._llm_plan", return_value=None):
            r = hl.run("fix the login bug")
        self.assertIn("DRY-RUN", r)
        self.assertIn("read_file", r)
        self.assertIn("done", r)
        last = hl._load()["runs"][-1]
        self.assertTrue(last["dry_run"])

    def test_gated_edits_when_live(self):
        with patch("brain.hands_layer._llm_plan",
                   return_value=None):
            r = hl.run("refactor auth module", dry_run=False)
        self.assertIn("LIVE (gated)", r)
        self.assertIn("gated", r)
        self.assertIn("trust accept_edits", r)

    def test_step_budget_clamped(self):
        with patch("brain.hands_layer._llm_plan", return_value=[
            {"action": "read_file", "target": "x"},
            {"action": "done"},
        ] * 30):
            hl.run("goal here longer than five chars", max_steps=500)
        # ABSOLUTE_MAX se zyada events kabhi nahi
        runs = hl._load()["runs"]
        self.assertTrue(runs, "run record missing")
        self.assertLessEqual(len(runs[-1]["events"]), hl.ABSOLUTE_MAX)

    def test_llm_plan_used_when_available(self):
        class FakeLLM:
            @staticmethod
            def ask(prompt):
                return ('[{"action":"read_file","target":"auth.py"},'
                        '{"action":"done"}]')
        with patch("brain.universal_llm.universal_llm",
                   create=True, new=FakeLLM):
            r = hl.run("custom goal")
        self.assertIn("read_file auth.py", r)

    def test_llm_plan_invalid_json_falls_back(self):
        with patch("brain.universal_llm.universal_llm",
                   create=True) as m:
            m.ask = lambda p: "not json at all"
            r = hl.run("fallback goal")
        self.assertIn("read_file", r)   # template fallback

    def test_status_empty_and_after_run(self):
        with patch("brain.hands_layer._llm_plan", return_value=None):
            self.assertIn("Koi", hl.status())
            hl.run("some goal here")
        self.assertIn("events", hl.status())

    def test_dispatcher_variants(self):
        self.assertIsNone(hl.handle_hands_command("aos hire q"))
        self.assertIn("Koi", hl.handle_hands_command("hands"))
        with patch("brain.hands_layer._llm_plan", return_value=None):
            self.assertIn("hands", hl.handle_hands_command("hands run x --max 3"))


if __name__ == "__main__":
    unittest.main()
