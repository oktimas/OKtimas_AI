# -*- coding: utf-8 -*-
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "build_digcomp3_skills.py"


def _load():
    spec = importlib.util.spec_from_file_location("digcomp3_builder", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class DigComp3BuilderTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out = Path(self.tmp.name) / "skills_world"
        self.mod = _load()
        self.mod.OUT = self.out

    def _run(self, *args):
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = self.mod.main(list(args))
        return code, buf.getvalue()

    def test_builds_21_competences(self):
        code, out = self._run()
        self.assertEqual(code, 0, out)
        root = self.out / "digcomp-3-0"
        self.assertEqual(len(list(root.glob("*/SKILL.md"))), 21)

    def test_content_and_frontmatter(self):
        code, out = self._run()
        self.assertEqual(code, 0, out)
        sample = next((self.out / "digcomp-3-0").glob("*/SKILL.md")).read_text(encoding="utf-8")
        self.assertTrue(sample.startswith("---"))
        self.assertIn("license: CC-BY-4.0", sample)
        self.assertIn("DigComp 3.0", sample)
        self.assertIn("Trust note", sample)

    def test_idempotent_and_check(self):
        code, out = self._run("--check")
        self.assertEqual(code, 1, out)
        code, out = self._run()
        self.assertEqual(code, 0, out)
        code, out = self._run()
        self.assertIn("written 0", out)
        code, out = self._run("--check")
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
