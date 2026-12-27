"""AG2 pattern layer tests — validation/speaker-method/guard."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import agent_os, groupchat_layer as gc, ag2_layer as ag2


class Ag2Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        for mod, attr in ((gc, "STATE_FILE"), (agent_os, "STATE_FILE"),
                          (ag2, "STATE_FILE")):
            val = str(Path(self.tmp.name) /
                      f"{mod.__name__.split('.')[-1]}.json")
            p = patch.object(mod, attr, val)
            p.start()
            self.addCleanup(p.stop)
        # ek chat bana kar seat do
        gc.gc_create("ag2-test")
        agent_os.hire("Tester1", "coder")
        gc.gc_join("GC-1", "Tester1")

    def test_validate_healthy_chat(self):
        gc.gc_run("GC-1", rounds=1)
        r = ag2.validate_chat("GC-1")
        self.assertIn("VALID", r)
        self.assertNotIn("no seats", r)

    def test_validate_flags_issues(self):
        r = ag2.validate_chat("GC-1")   # never run
        self.assertIn("never run", r)

    def test_validate_unknown_chat(self):
        self.assertIn("❌", ag2.validate_chat("GC-99"))

    def test_speaker_method_cycle(self):
        r = ag2.set_speaker_method("GC-1", "status")
        self.assertIn("auto", r)   # default
        r = ag2.set_speaker_method("GC-1", "round_robin")
        self.assertIn("round_robin", r)
        r = ag2.set_speaker_method("GC-1", "status")
        self.assertIn("round_robin", r)
        self.assertIn("❌", ag2.set_speaker_method("GC-1", "chaos"))

    def test_guard_cycle(self):
        r = ag2.set_guard("GC-1")
        self.assertIn("3", r)
        r = ag2.set_guard("GC-1", "5")
        self.assertIn("→ 5", r)
        self.assertIn("❌", ag2.set_guard("GC-1", "50"))
        self.assertIn("❌", ag2.set_guard("GC-1", "abc"))

    def test_dispatcher(self):
        self.assertIsNone(ag2.handle_ag2_command("aos hire z"))
        self.assertIn("ag2 commands", ag2.handle_ag2_command("ag2 bogus"))
        r = ag2.handle_ag2_command("ag2 validate GC-1")
        self.assertIn("VALID", r)


if __name__ == "__main__":
    unittest.main()
