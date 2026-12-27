"""Aider pattern layer tests — feature map + search/replace edits."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import aider_layer as al


class RepoMapTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def _write(self, rel: str, content: str):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return p

    def test_map_shows_tree_and_symbols(self):
        self._write("app.py", "def main():\n    pass\n\nclass Engine:\n    pass\n")
        self._write("utils/helper.py", "def clean(x):\n    return x\n")
        self._write("readme.txt", "not code")
        r = al.build_repo_map(str(self.root))
        self.assertIn("app.py", r)
        self.assertIn("main", r)
        self.assertIn("Engine", r)
        self.assertIn("utils/helper.py", r)
        self.assertIn("clean", r)
        self.assertNotIn("readme.txt", r)   # non-code filtered

    def test_map_budget_respected(self):
        for i in range(30):
            self._write(f"m{i}.py", f"def f{i}():\n    pass\n")
        r = al.build_repo_map(str(self.root), max_chars=600)
        self.assertLessEqual(len(r), 900)   # budget + header tolerance

    def test_map_missing_dir(self):
        self.assertIn("❌", al.build_repo_map("Z:/nahi-hai"))


class SearchReplaceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.f = Path(self.tmp.name) / "code.py"
        self.f.write_text("def greet():\n    print('hello')\n",
                          encoding="utf-8")

    BLOCK = ("<<<<<<< SEARCH\n    print('hello')\n=======\n"
             "    print('salaam')\n>>>>>>> REPLACE")

    def test_parse_blocks(self):
        blocks = al.parse_blocks(self.BLOCK)
        self.assertEqual(len(blocks), 1)
        self.assertEqual(blocks[0][0], "    print('hello')")
        self.assertEqual(blocks[0][1], "    print('salaam')")

    def test_apply_changes_code(self):
        r = al.apply_blocks(str(self.f), self.BLOCK)
        self.assertIn("✅ 1/1", r)
        self.assertIn("salaam", self.f.read_text(encoding="utf-8"))

    def test_apply_no_match_reports(self):
        bad = self.BLOCK.replace("print('hello')", "print('missing')")
        r = al.apply_blocks(str(self.f), bad)
        self.assertIn("❌ 0/1", r)
        # file untouched
        self.assertIn("hello", self.f.read_text(encoding="utf-8"))

    def test_dry_run_no_write(self):
        r = al.apply_blocks(str(self.f), self.BLOCK, dry_run=True)
        self.assertIn("DRY-RUN", r)
        self.assertIn("---", r)   # unified diff marker
        self.assertIn("hello", self.f.read_text(encoding="utf-8"))

    def test_multiple_blocks(self):
        two = (self.BLOCK + "\n<<<<<<< SEARCH\ndef greet():\n=======\n"
               "def greet_ur():\n>>>>>>> REPLACE")
        r = al.apply_blocks(str(self.f), two)
        self.assertIn("✅ 2/2", r)
        content = self.f.read_text(encoding="utf-8")
        self.assertIn("salaam", content)
        self.assertIn("def greet_ur", content)

    def test_missing_file(self):
        self.assertIn("❌", al.apply_blocks("Z:/no.py", self.BLOCK))

    def test_diff_preview(self):
        r = al.preview_diff(str(self.f), self.BLOCK)
        self.assertIn("DRY-RUN", r)
        self.assertIn("+++", r)

    def test_dispatcher(self):
        self.assertIsNone(al.handle_aider_command("aos hire z"))
        self.assertIn("aider commands", al.handle_aider_command("aider bogus"))


if __name__ == "__main__":
    unittest.main()
