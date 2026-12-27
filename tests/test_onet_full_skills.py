# -*- coding: utf-8 -*-
"""O*NET full-taxonomy builder tests — offline, synthetic tiny DB.

Builder ko temp OUT + temp DB par chalaya jata hai; real skills_world/ nahi
chhoota. Cover: descriptors, DWA, technology dedupe, emerging tasks,
idempotency aur --check mode.
"""
import importlib.util
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "build_onet_full_skills.py"

SAMPLE = {
    "Skills.txt": (
        "O*NET-SOC Code\tElement ID\tElement Name\tScale ID\tData Value\n"
        "11-1011.00\t2.A.1.a\tReading Comprehension\tIM\t4.12\n"
        "11-1011.00\t2.A.1.a\tReading Comprehension\tLV\t4.62\n"
        "15-1252.00\t2.B.3.a\tProgramming\tIM\t4.50\n"
    ),
    "DWA Reference.txt": (
        "Element ID\tIWA ID\tDWA ID\tDWA Title\n"
        "4.A.1.a.1\t4.A.1.a.1.I01\t4.A.1.a.1.I01.D01\tReview art or design materials.\n"
    ),
    "Technology Skills.txt": (
        "O*NET-SOC Code\tExample\tCommodity Code\tCommodity Title\tHot Technology\tIn Demand\n"
        "11-1011.00\tAdobe Acrobat\t43232202\tDocument management software\tY\tN\n"
        "11-1011.00\tMicrosoft Excel\t43232104\tSpreadsheet software\tY\tY\n"
    ),
    "Emerging Tasks.txt": (
        "O*NET-SOC Code\tTask\tCategory\tOriginal Task ID\tOriginal Task\tDate\tDomain Source\n"
        "11-1011.00\tEvaluate new AI tooling for operations.\tNew\tn/a\tn/a\t08/2025\tExpert\n"
    ),
    "Task Statements.txt": (
        "O*NET-SOC Code\tTask ID\tTask\tTask Type\tIncumbent\n"
        "11-1011.00\t10001\tApprove organizational policies.\tCore\tn/a\n"
        "15-1252.00\t10002\tApprove organizational policies.\tCore\tn/a\n"
    ),
    "Occupation Data.txt": (
        "O*NET-SOC Code\tTitle\tDescription\n"
        "11-1011.00\tChief Executives\tDirect organizational operations.\n"
    ),
}


def _load():
    spec = importlib.util.spec_from_file_location("onet_full_builder", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class OnetFullBuilderTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / "db"
        self.db.mkdir()
        for name, text in SAMPLE.items():
            (self.db / name).write_text(text, encoding="utf-8")
        self.out = Path(self.tmp.name) / "skills_world"
        self.mod = _load()
        self.mod.DB_CANDIDATES = (str(self.db),)
        self.mod.OUT = self.out

    def _run(self, *args):
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = self.mod.main(list(args))
        return code, buf.getvalue()

    def test_builds_expected_collections(self):
        code, out = self._run()
        self.assertEqual(code, 0, out)
        self.assertTrue((self.out / "onet-skills" / "reading-comprehension" / "SKILL.md").is_file())
        self.assertTrue((self.out / "onet-skills" / "programming" / "SKILL.md").is_file())
        self.assertTrue((self.out / "onet-dwa").is_dir())
        self.assertTrue((self.out / "onet-tech" / "adobe-acrobat" / "SKILL.md").is_file())
        self.assertTrue((self.out / "onet-emerging-tasks").is_dir())
        # tasks collection is opt-in
        self.assertFalse((self.out / "onet-tasks").is_dir())

    def test_frontmatter_and_dedupe(self):
        pre = self.out / "esco" / "microsoft-excel"
        pre.mkdir(parents=True)
        (pre / "SKILL.md").write_text("---\nname: microsoft-excel\n---\n", encoding="utf-8")
        code, out = self._run()
        self.assertEqual(code, 0, out)
        self.assertFalse((self.out / "onet-tech" / "microsoft-excel").exists())
        text = (self.out / "onet-tech" / "adobe-acrobat" / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---"))
        self.assertIn("license: CC-BY-4.0", text)
        self.assertIn("Trust note", text)

    def test_include_tasks_flag(self):
        code, out = self._run("--include-tasks")
        self.assertEqual(code, 0, out)
        coll = self.out / "onet-tasks"
        self.assertTrue(coll.is_dir())
        # same task title, do occupations -> base slug + deterministic hash slug
        dirs = sorted(p.name for p in coll.iterdir())
        self.assertEqual(len(dirs), 2, dirs)
        self.assertIn("approve-organizational-policies", dirs)
        text = (coll / "approve-organizational-policies" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Chief Executives", text)
        self.assertIn("license: CC-BY-4.0", text)
        code, out = self._run("--check", "--include-tasks")
        self.assertEqual(code, 0, out)

    def test_idempotent_and_check_mode(self):
        code, out = self._run("--check")
        self.assertEqual(code, 1, out)  # nothing built yet -> stale
        code, out = self._run()
        self.assertEqual(code, 0, out)
        code, out = self._run()
        self.assertEqual(code, 0, out)
        self.assertIn("written 0", out)
        code, out = self._run("--check")
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
