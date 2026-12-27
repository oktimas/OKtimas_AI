# -*- coding: utf-8 -*-
from __future__ import annotations
import os, shutil, tempfile, unittest, json
_TMP = tempfile.mkdtemp(prefix="doc_struct_test_")
os.environ["OKTIMAS_DOC_STRUCT_DIR"] = _TMP
from brain import doc_struct_layer as ds  # noqa: E402

MD = """# Title
Author: Hassan

Intro paragraph here.

- one
- two

| A | B |
|---|---|
| 1 | 2 |

```python
print('hi')
```
"""

HTML = "<h1>Hi</h1><p>Hello <b>world</b></p><ul><li>a</li><li>b</li></ul>"

class DocStructTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(_TMP, ignore_errors=True)

    def test_check(self):
        r = ds.tool_doc_struct("check")
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["upstreams"]), 3)

    def test_extract_markdown(self):
        r = ds.tool_doc_struct("extract", source=MD)
        types = [e["type"] for e in r["elements"]]
        self.assertIn("heading", types)
        self.assertIn("list", types)
        self.assertIn("table", types)
        self.assertIn("code", types)
        self.assertIn("metadata", types)

    def test_extract_html(self):
        r = ds.tool_doc_struct("extract", source=HTML, fmt="html")
        self.assertTrue(r["ok"])
        self.assertGreaterEqual(r["count"], 2)

    def test_chunk(self):
        r = ds.tool_doc_struct("chunk", source=MD, max_chars=120, overlap=20)
        self.assertTrue(r["ok"])
        self.assertGreaterEqual(r["count"], 1)
        self.assertTrue(all(c["chars"] <= 120 for c in r["chunks"]))

    def test_metadata(self):
        r = ds.tool_doc_struct("metadata", source=MD)
        self.assertEqual(r["metadata"].get("Author"), "Hassan")

    def test_agent_plan(self):
        r = ds.tool_doc_struct("agent_plan", source=MD)
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["steps"]), 5)
        self.assertTrue(r["hints"]["has_table"])

    def test_url_reject(self):
        r = ds.tool_doc_struct("extract", source="https://evil.test")
        self.assertFalse(r["ok"])

    def test_path_reject(self):
        r = ds.tool_doc_struct("extract", source="../secret")
        self.assertFalse(r["ok"])

    def test_too_long(self):
        r = ds.tool_doc_struct("extract", source="x" * 200001)
        self.assertFalse(r["ok"])

    def test_events_redacted(self):
        ds._audit("k", "sk-abcdefghijklmnop")
        self.assertNotIn("abcdefghijklmnop", str(ds.events(10)))

    def test_stats_clean(self):
        self.assertTrue(ds.stats()["ok"])
        self.assertTrue(ds.clean("CLEAN ALL")["ok"])

    def test_dispatcher_never_raises(self):
        self.assertFalse(ds.tool_doc_struct("bogus")["ok"])

    def test_command_handler(self):
        out = ds.handle_doc_struct_command("doc_struct check")
        self.assertTrue(json.loads(out)["ok"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
