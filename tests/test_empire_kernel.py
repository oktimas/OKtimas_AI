"""Empire Kernel tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_kernel as ek
from brain import memory_layer as ml


class EmpireKernelTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(ml, "STATE_FILE",
                         str(Path(self.tmp.name) / "memory_state.json"))
        p.start()
        self.addCleanup(p.stop)
        self.addCleanup(os.environ.pop, "OKTIMAS_EMPIRE_KERNEL", None)

    def test_off_by_default(self):
        os.environ.pop("OKTIMAS_EMPIRE_KERNEL", None)
        self.assertFalse(ek.enabled())
        self.assertEqual(ek.agent_context("Ali", "some task"), "")

    def test_on_with_env(self):
        os.environ["OKTIMAS_EMPIRE_KERNEL"] = "on"
        self.assertTrue(ek.enabled())

    def test_remember_and_recall_roundtrip(self):
        os.environ["OKTIMAS_EMPIRE_KERNEL"] = "on"
        self.assertTrue(ek.remember("Bilal shipped login page v2"))
        rows = ek.recall("login page")
        self.assertTrue(rows)
        ctx = ek.agent_context("Ali", "login page")
        self.assertIn("EMPIRE MEMORY", ctx)
        self.assertIn("login page", ctx)

    def test_record_output_never_crashes(self):
        os.environ["OKTIMAS_EMPIRE_KERNEL"] = "on"
        ek.record_output("Bilal", "build x", "done y")   # no raise
        ek.record_output("", "", "")                      # empty safe
        # kernel off — silent no-op
        os.environ.pop("OKTIMAS_EMPIRE_KERNEL", None)
        ek.record_output("Bilal", "build z", "done w")

    def test_session_note(self):
        os.environ["OKTIMAS_EMPIRE_KERNEL"] = "on"
        r = ek.session_note("launch", "Deadline Friday 5pm")
        self.assertIn("saved", r)

    def test_empire_status_both_states(self):
        os.environ.pop("OKTIMAS_EMPIRE_KERNEL", None)
        self.assertIn("OFF", ek.empire_status())
        os.environ["OKTIMAS_EMPIRE_KERNEL"] = "on"
        self.assertIn("ON", ek.empire_status())


class KernelCrossLayerTests(unittest.TestCase):
    """Cross-agent recall — crew output ko flow/gc agent recall kare."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(ml, "STATE_FILE",
                         str(Path(self.tmp.name) / "mem.json"))
        p.start()
        self.addCleanup(p.stop)
        os.environ["OKTIMAS_EMPIRE_KERNEL"] = "on"
        self.addCleanup(os.environ.pop, "OKTIMAS_EMPIRE_KERNEL", None)

    def test_crew_output_recallable_by_other_agent(self):
        # crew member writes output
        ek.record_output("Umar", "Analyze sales", "Revenue up 12% in Q3")
        # flow agent recalls it
        ctx = ek.agent_context("flow-writer", "sales analysis")
        self.assertIn("Revenue up 12%", ctx)
        # group chat agent recalls too
        ctx2 = ek.agent_context("Zed", "Q3 revenue")
        self.assertIn("Revenue up", ctx2)


if __name__ == "__main__":
    unittest.main()
