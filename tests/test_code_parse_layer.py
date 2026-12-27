# -*- coding: utf-8 -*-
from __future__ import annotations
import os, shutil, tempfile, unittest, json
_TMP = tempfile.mkdtemp(prefix="code_parse_test_")
os.environ["OKTIMAS_CODE_PARSE_DIR"] = _TMP
from brain import code_parse_layer as cp  # noqa: E402

PY = """
import os
from math import sqrt

class Box:
    def area(self):
        return 1

def hello(name):
    print(name)
""".strip()

JS = """
import {x} from './x'
class A {}
function hi() { console.log('hi') }
const f = () => 1
""".strip()

class CodeParseTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(_TMP, ignore_errors=True)

    def test_check(self):
        r = cp.tool_code_parse("check")
        self.assertTrue(r["ok"])
        self.assertIn("python", r["languages"])

    def test_parse_python(self):
        r = cp.tool_code_parse("parse", source=PY, lang="python")
        self.assertTrue(r["ok"])
        kinds = {n["kind"] for n in r["nodes"]}
        self.assertIn("function", kinds)
        self.assertIn("class", kinds)
        self.assertIn("import", kinds)

    def test_symbols_filter(self):
        r = cp.tool_code_parse("symbols", source=PY, lang="python", kind="function")
        names = {n.get("name") for n in r["symbols"]}
        self.assertIn("hello", names)
        self.assertIn("area", names)

    def test_outline(self):
        r = cp.tool_code_parse("outline", source=PY, lang="py")
        self.assertTrue(all(n["kind"] in ("function","class","import") for n in r["outline"]))

    def test_detect_js(self):
        r = cp.parse(JS)
        self.assertEqual(r["lang"], "javascript")

    def test_unsupported_lang(self):
        r = cp.tool_code_parse("parse", source="x", lang="brainfuck")
        self.assertFalse(r["ok"])

    def test_too_long(self):
        r = cp.tool_code_parse("parse", source="x" * 200001)
        self.assertFalse(r["ok"])

    def test_url_reject(self):
        r = cp.tool_code_parse("parse", source="https://evil.test")
        self.assertFalse(r["ok"])

    def test_events_redacted(self):
        cp._audit("secret", "ghp_abcdefghijklmnop")
        self.assertNotIn("abcdefghijklmnop", str(cp.events(10)))

    def test_stats_clean(self):
        self.assertTrue(cp.stats()["ok"])
        self.assertTrue(cp.clean("CLEAN ALL")["ok"])

    def test_dispatcher_never_raises(self):
        self.assertFalse(cp.tool_code_parse("nope")["ok"])

    def test_command_handler(self):
        out = cp.handle_code_parse_command("code_parse check")
        self.assertTrue(json.loads(out)["ok"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
