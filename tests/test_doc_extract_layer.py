# -*- coding: utf-8 -*-
"""Tests for brain.doc_extract_layer — repos #63/#65/#67/#68."""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest

_TMP = tempfile.mkdtemp(prefix="doc_extract_test_")
os.environ["OKTIMAS_DOC_EXTRACT_DIR"] = _TMP

from brain import doc_extract_layer as de  # noqa: E402


class DocExtractTests(unittest.TestCase):
    def setUp(self):
        de.clean("CLEAN ALL")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(_TMP, ignore_errors=True)

    def test_check(self):
        r = de.tool_doc_extract("check")
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["upstreams"]), 4)
        self.assertIn("mixed", r["license"])

    def test_html_heading(self):
        r = de.tool_doc_extract("html_to_md", source="<h1>Hello World</h1>")
        self.assertTrue(r["ok"])
        self.assertEqual(r["markdown"], "# Hello World")

    def test_html_bold_italic(self):
        r = de.tool_doc_extract("html_to_md",
                                source="<p><strong>bold</strong> and <em>em</em></p>")
        self.assertTrue(r["ok"])
        self.assertIn("**bold**", r["markdown"])
        self.assertIn("*em*", r["markdown"])

    def test_html_link(self):
        r = de.tool_doc_extract("html_to_md",
                                source="<a href='https://x.test'>site</a>")
        self.assertTrue(r["ok"])
        self.assertIn("[site](https://x.test)", r["markdown"])

    def test_html_list(self):
        r = de.tool_doc_extract("html_to_md",
                                source="<ul><li>one</li><li>two</li></ul>")
        self.assertTrue(r["ok"])
        self.assertIn("- one", r["markdown"])
        self.assertIn("- two", r["markdown"])

    def test_html_table(self):
        r = de.tool_doc_extract(
            "html_to_md",
            source="<table><tr><th>A</th><th>B</th></tr>"
                   "<tr><td>1</td><td>2</td></tr></table>")
        self.assertTrue(r["ok"])
        self.assertIn("| A | B |", r["markdown"])
        self.assertIn("|---|---|", r["markdown"])
        self.assertIn("| 1 | 2 |", r["markdown"])

    def test_html_entity_unescape(self):
        r = de.tool_doc_extract("html_to_md", source="<p>Tom &amp; Jerry</p>")
        self.assertIn("Tom & Jerry", r["markdown"])

    def test_html_url_reject(self):
        r = de.tool_doc_extract("html_to_md", source="https://evil.test/x")
        self.assertFalse(r["ok"])

    def test_html_path_reject(self):
        r = de.tool_doc_extract("html_to_md", source="../secret.txt")
        self.assertFalse(r["ok"])

    def test_html_too_long(self):
        r = de.tool_doc_extract("html_to_md", source="x" * 200001)
        self.assertFalse(r["ok"])

    def test_pdf_info(self):
        model = {"pages": [{"text": "abc", "blocks": []},
                           {"text": "de", "blocks": []}],
                 "metadata": {"title": "Demo", "key": "sk-abcdefgh1234"}}
        r = de.tool_doc_extract("pdf_info", model=model)
        self.assertTrue(r["ok"])
        self.assertEqual(r["pages"], 2)
        self.assertEqual(r["chars"], 5)
        self.assertIn("MASKED", r["metadata"]["key"])

    def test_pdf_extract_all(self):
        model = {"pages": [{"text": "one"}, {"text": "two"}]}
        r = de.tool_doc_extract("pdf_extract", model=model)
        self.assertEqual(r["text"], "one\n\ntwo")

    def test_pdf_extract_page_blocks(self):
        model = {"pages": [{"text": "one", "blocks": [
            {"text": "b", "x": 1.234, "y": 2, "w": 3, "h": 4}]}]}
        r = de.tool_doc_extract("pdf_extract", model=model, page=0, blocks=True)
        self.assertEqual(r["text"], "one")
        self.assertEqual(r["blocks"][0]["x"], 1.23)

    def test_pdf_extract_page_range(self):
        model = {"pages": [{"text": "one"}]}
        r = de.tool_doc_extract("pdf_extract", model=model, page=9)
        self.assertFalse(r["ok"])

    def test_pdf_search(self):
        model = {"pages": [{"text": "alpha beta"}, {"text": "beta gamma"}]}
        r = de.tool_doc_extract("pdf_search", model=model, query="beta")
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)
        self.assertEqual([h["page"] for h in r["hits"]], [0, 1])

    def test_pdf_search_case_sensitive(self):
        model = {"pages": [{"text": "Alpha beta"}]}
        r = de.tool_doc_extract("pdf_search", model=model, query="alpha",
                                case_sensitive=True)
        self.assertEqual(r["count"], 0)

    def test_pdf_search_empty(self):
        r = de.tool_doc_extract("pdf_search", model={"pages": []}, query="")
        self.assertFalse(r["ok"])

    def test_table_extract(self):
        source = "name | age\n--- | ---\nAli | 13\nSara | 14"
        r = de.tool_doc_extract("table_extract", source=source)
        self.assertTrue(r["ok"])
        self.assertEqual(r["columns"], ["name", "age"])
        self.assertEqual(r["count"], 2)
        self.assertEqual(r["rows"][0], {"name": "Ali", "age": "13"})

    def test_table_extract_no_header(self):
        source = "a | b\nc | d"
        r = de.tool_doc_extract("table_extract", source=source, header=False)
        self.assertEqual(r["columns"], ["c0", "c1"])
        self.assertEqual(r["count"], 2)

    def test_table_extract_empty(self):
        r = de.tool_doc_extract("table_extract", source="single line")
        self.assertFalse(r["ok"])

    def test_docx_parse(self):
        spec = {"blocks": [
            {"type": "paragraph", "text": "Hello", "style": "Title"},
            {"type": "table", "rows": [["A", "B"], ["1", "2"]]},
        ]}
        r = de.tool_doc_extract("docx_parse", spec=spec)
        self.assertTrue(r["ok"])
        self.assertEqual(r["paragraphs"][0]["text"], "Hello")
        self.assertEqual(r["tables"][0]["rows"], [["A", "B"], ["1", "2"]])
        self.assertEqual(r["text"], "Hello")

    def test_docx_parse_json_string(self):
        spec = json.dumps({"blocks": [{"type": "paragraph", "text": "X"}]})
        r = de.tool_doc_extract("docx_parse", spec=spec)
        self.assertTrue(r["ok"])
        self.assertEqual(r["text"], "X")

    def test_docx_parse_bad_block(self):
        spec = {"blocks": [{"type": "image", "text": "x"}]}
        r = de.tool_doc_extract("docx_parse", spec=spec)
        self.assertFalse(r["ok"])

    def test_export(self):
        r = de.tool_doc_extract("export", source="<h1>Report</h1>", name="demo")
        self.assertTrue(r["ok"])
        self.assertGreater(len(r["token"]), 8)
        self.assertEqual(r["chars"], len("# Report"))

    def test_events_redacted(self):
        de._audit("secret", "ghp_abcdefghijklmnop")
        joined = json.dumps(de.events(50)["events"])
        self.assertIn("MASKED", joined)
        self.assertNotIn("abcdefghijklmnop", joined)

    def test_stats(self):
        r = de.stats()
        self.assertEqual(len(r["upstreams"]), 4)
        self.assertIn("AGPL", r["license"])

    def test_clean_guard(self):
        r = de.clean("yes")
        self.assertFalse(r["ok"])

    def test_dispatcher_never_raises(self):
        r = de.tool_doc_extract("bogus")
        self.assertFalse(r["ok"])

    def test_command_handler(self):
        out = de.handle_doc_extract_command(
            "doc_extract html_to_md source=<h1>Hi</h1>")
        data = json.loads(out)
        self.assertTrue(data["ok"])
        self.assertEqual(data["markdown"], "# Hi")


if __name__ == "__main__":
    unittest.main(verbosity=2)
