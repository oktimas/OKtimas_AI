# -*- coding: utf-8 -*-
from __future__ import annotations
import os, shutil, tempfile, unittest
_TMP = tempfile.mkdtemp(prefix="fast_search_test_")
os.environ["OKTIMAS_FAST_SEARCH_DIR"] = _TMP
from brain import fast_search_layer as fs  # noqa: E402

class FastSearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = tempfile.mkdtemp(prefix="fs_root_")
        with open(os.path.join(cls.root, "a.py"), "w", encoding="utf-8") as f:
            f.write("def hello():\n    return 1\n# hello again\n")
        with open(os.path.join(cls.root, "b.txt"), "w", encoding="utf-8") as f:
            f.write("Hello WORLD\nbye\n")
        os.mkdir(os.path.join(cls.root, "sub"))
        with open(os.path.join(cls.root, "sub", "c.py"), "w", encoding="utf-8") as f:
            f.write("def world():\n    pass\n")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.root, ignore_errors=True)
        shutil.rmtree(_TMP, ignore_errors=True)

    def test_check(self):
        r = fs.tool_fast_search("check")
        self.assertTrue(r["ok"])
        self.assertIn("ripgrep", r["upstream"])

    def test_search_literal(self):
        r = fs.tool_fast_search("search", pattern="hello", root=self.root, literal=True)
        self.assertTrue(r["ok"])
        self.assertGreaterEqual(r["count"], 2)

    def test_search_regex_case_insensitive(self):
        r = fs.tool_fast_search("search", pattern="hello", root=self.root, case_sensitive=False)
        self.assertGreaterEqual(r["count"], 3)

    def test_search_include(self):
        r = fs.tool_fast_search("search", pattern="hello", root=self.root, include="*.py", case_sensitive=False)
        self.assertTrue(all(h["path"].endswith(".py") for h in r["hits"]))

    def test_search_context(self):
        r = fs.search("return 1", self.root, context=1, literal=True)
        self.assertEqual(r["count"], 1)
        self.assertGreaterEqual(len(r["hits"][0]["context"]), 2)

    def test_files(self):
        r = fs.tool_fast_search("files", root=self.root, include="*.py")
        self.assertEqual(r["count"], 2)

    def test_count(self):
        r = fs.tool_fast_search("count", pattern="def", root=self.root, literal=True)
        self.assertTrue(r["ok"])
        self.assertEqual(r["total"], 2)

    def test_bad_regex(self):
        r = fs.tool_fast_search("search", pattern="[", root=self.root)
        self.assertFalse(r["ok"])

    def test_missing_root(self):
        r = fs.tool_fast_search("search", pattern="x", root=os.path.join(self.root, "nope"))
        self.assertFalse(r["ok"])

    def test_stats_clean(self):
        self.assertTrue(fs.stats()["ok"])
        self.assertFalse(fs.clean("no")["ok"])
        self.assertTrue(fs.clean("CLEAN ALL")["ok"])

    def test_events_redacted(self):
        fs._audit("k", "sk-abcdefgh1234")
        self.assertIn("MASKED", str(fs.events(10)))
        self.assertNotIn("abcdefgh1234", str(fs.events(10)))

    def test_dispatcher_never_raises(self):
        self.assertFalse(fs.tool_fast_search("bogus")["ok"])

    def test_command_handler(self):
        import json
        out = fs.handle_fast_search_command(f"fast_search search pattern=hello root={self.root}")
        self.assertTrue(json.loads(out)["ok"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
