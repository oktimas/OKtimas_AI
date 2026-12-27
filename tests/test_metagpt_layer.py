"""MetaGPT SOP layer tests."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import metagpt_layer as mg


class SopTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(mg, "STATE_FILE",
                         str(Path(self.tmp.name) / "sop.json"))
        p.start()
        self.addCleanup(p.stop)
        # LLM deterministic
        llm = patch("brain.universal_llm.universal_llm", create=True)
        mock = llm.start()
        mock.ask = lambda prompt: f"DELIVERABLE for: {prompt[:60]}"
        self.addCleanup(llm.stop)

    def test_full_chain_pm_to_qa(self):
        r = mg.sop_create("todo app with auth")
        self.assertIn("SOP-1", r)
        for expected_file in ("requirements.md", "design.md",
                              "implementation.py", "test_plan.md"):
            mg.sop_step("SOP-1")
        # chain passes previous output context
        self.assertIn("COMPLETE", mg.sop_step("SOP-1"))
        show = mg.sop_show("SOP-1")
        self.assertIn("4/4", show)

    def test_step_requires_project(self):
        self.assertIn("❌", mg.sop_step("SOP-99"))

    def test_step_after_completion(self):
        mg.sop_create("my project goal x")
        for _ in range(4):
            mg.sop_step("SOP-1")
        r = mg.sop_step("SOP-1")
        self.assertIn("COMPLETE", r)

    def test_chain_passes_previous_context(self):
        mg.sop_create("chain context test")
        captured = {}

        def fake_ask(prompt):
            captured["prompt"] = prompt
            return "out"

        with patch("brain.universal_llm.universal_llm", create=True) as m:
            m.ask = fake_ask
            mg.sop_step("SOP-1")   # PM
            mg.sop_step("SOP-1")   # Architect — should include requirements
        self.assertIn("requirements.md", captured["prompt"])

    def test_create_validation(self):
        self.assertIn("❌", mg.sop_create("short"))

    def test_dispatcher(self):
        self.assertIsNone(mg.handle_sop_command("aos hire z"))
        self.assertIn("Koi SOP", mg.handle_sop_command("sop list"))
        self.assertIn("sop commands", mg.handle_sop_command("sop bogus"))


if __name__ == "__main__":
    unittest.main()
