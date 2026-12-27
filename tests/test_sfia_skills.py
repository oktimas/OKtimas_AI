# -*- coding: utf-8 -*-
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "build_sfia_skills.py"


def _load():
    spec = importlib.util.spec_from_file_location("sfia_builder", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class SfiaBuilderTest(unittest.TestCase):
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

    def test_builds_147_skills(self):
        code, out = self._run()
        self.assertEqual(code, 0, out)
        root = self.out / "sfia"
        self.assertEqual(len(list(root.glob("*/SKILL.md"))), 147)

    def test_content_and_frontmatter(self):
        code, out = self._run()
        self.assertEqual(code, 0, out)
        sample = next((self.out / "sfia").glob("*/SKILL.md")).read_text(encoding="utf-8")
        self.assertTrue(sample.startswith("---"))
        self.assertIn("license: SFIA Foundation (free to use)", sample)
        self.assertIn("SFIA", sample)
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
