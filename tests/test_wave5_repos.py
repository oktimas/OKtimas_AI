"""Wave-5 repos tests — hindsight, skill framework, intake."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.hindsight_integration import hs_retain, hs_recall, hs_command
from tools.skill_framework import skill_list, skill_load, check_result
from tools.repo_intake import intake_add, intake_command


class HindsightTests(unittest.TestCase):
    def test_graceful(self):
        self.assertIn("🧠", hs_retain("wave5 test memory"))
        self.assertIn("🧠", hs_recall("wave5"))
        self.assertIn("hindsight", hs_command("status"))


class SkillFrameworkTests(unittest.TestCase):
    def test_discovery(self):
        rows = skill_list()
        self.assertGreaterEqual(len(rows), 100)

    def test_load(self):
        # claude-legal-skill was quarantined as dead weight (2026-12-19);
        # load a live skill from the current pack instead.
        out = skill_load("analyze-stats")
        self.assertIn("SKILL", out)

    def test_schema(self):
        r = check_result(False)
        self.assertFalse(r["detected"])
        self.assertEqual(r["failreason"], "not detected")


class IntakeTests(unittest.TestCase):
    def test_add_dedupe(self):
        a = intake_add("https://github.com/vectorize-io/hindsight")
        self.assertIn("#", a)
        b = intake_add("https://github.com/vectorize-io/hindsight")
        self.assertIn("duplicate", b)


if __name__ == "__main__":
    unittest.main()
