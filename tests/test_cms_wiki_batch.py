"""Offline tests — CMS/wiki batch 3 (Etherpad #204, Wiki.js #191 + HedgeDoc #203, DokuWiki #194)."""
from __future__ import annotations

import unittest

from brain import dokuwiki_integration as doku
from brain import etherpad_integration as pad
from brain import wikijs_integration as wiki

DOKU = """====== My Page ======
Some **bold** and //italic// text with a [[https://example.com|link]].
  * first
  * second
  - one
  - two
<code>
if (a < b) { x(); }
</code>
"""


class EtherpadTests(unittest.TestCase):
    def test_api_url(self) -> None:
        out = pad.api_url("https://pad.example", "getText", {"padID": "notes", "rev": "2"})
        self.assertTrue(out["ok"], out)
        self.assertIn("/api/1.2.15/getText?", out["url"])
        self.assertIn("padID=notes", out["url"])

    def test_apikey_refused(self) -> None:
        out = pad.api_url("https://pad.example", "getText", {"apikey": "secret"})
        self.assertFalse(out["ok"])
        self.assertIn("apikey", out["error"])

    def test_validation(self) -> None:
        self.assertFalse(pad.api_url("ftp://x", "getText")["ok"])
        self.assertFalse(pad.api_url("https://x", "notAnEndpoint")["ok"])

    def test_parse_and_stats(self) -> None:
        text = "# Title\n\n- item one\n* item two\n"
        parsed = pad.parse_text_export(text)
        self.assertTrue(parsed["ok"])
        self.assertEqual(parsed["line_count"], 4)
        stats = pad.pad_stats(text)
        self.assertEqual(stats["headings"], 1)
        self.assertEqual(stats["bullets"], 2)
        self.assertGreater(stats["words"], 0)


class WikiTests(unittest.TestCase):
    def test_wikijs_query(self) -> None:
        out = wiki.wikijs_query(limit=10, path_filter="docs")
        self.assertTrue(out["ok"])
        self.assertIn("pages { list(limit: 10", out["query"])
        self.assertIn('filter: { path: "docs" }', out["query"])
        self.assertIn("pages.list", out["operation"])

    def test_wikijs_query_validation(self) -> None:
        self.assertTrue(wiki.wikijs_query(limit=999)["ok"])
        self.assertIn("limit: 100", wiki.wikijs_query(limit=999)["query"])

    def test_hedgedoc_roundtrip(self) -> None:
        built = wiki.hedgedoc_build_note("My note", "Body text", tags=["work", "admin"],
                                        description="demo")
        self.assertTrue(built["ok"], built)
        self.assertIn("tags: [work, admin]", built["note"])
        parsed = wiki.hedgedoc_parse_note(built["note"])
        self.assertEqual(parsed["title"], "My note")
        self.assertEqual(parsed["tags"], ["work", "admin"])
        self.assertIn("Body text", parsed["body"])
        self.assertEqual(parsed["frontmatter"]["description"], "demo")

    def test_hedgedoc_without_frontmatter(self) -> None:
        parsed = wiki.hedgedoc_parse_note("# Plain title\n\ntext")
        self.assertEqual(parsed["title"], "Plain title")
        self.assertEqual(parsed["frontmatter"], {})

    def test_url_and_bad_input(self) -> None:
        self.assertEqual(wiki.wiki_url("https://wiki.example", "docs/start")["url"],
                         "https://wiki.example/docs/start")
        self.assertFalse(wiki.wiki_url("nope")["ok"])
        self.assertFalse(wiki.hedgedoc_build_note("")["ok"])


class DokuWikiTests(unittest.TestCase):
    def test_to_html(self) -> None:
        out = doku.to_html(DOKU)
        self.assertTrue(out["ok"], out)
        html = out["html"]
        self.assertIn("<h1>My Page</h1>", html)
        self.assertIn("<strong>bold</strong>", html)
        self.assertIn("<em>italic</em>", html)
        self.assertIn('<a href="https://example.com">link</a>', html)
        self.assertIn("<ul>", html)
        self.assertIn("<ol>", html)
        self.assertIn("<code>", html)
        self.assertIn("a &lt; b", html)  # escaping

    def test_plain_text(self) -> None:
        out = doku.plain_text("====== T ======\n**bold** [[x|label]]")
        self.assertIn("T", out["text"])
        self.assertIn("bold", out["text"])
        self.assertIn("label", out["text"])

    def test_bad_input(self) -> None:
        self.assertFalse(doku.to_html(None)["ok"])
        self.assertFalse(doku.plain_text(42)["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(pad.info()["license"], "Apache-2.0")
        self.assertEqual(wiki.info()["license"], "AGPL-3.0")
        self.assertEqual(doku.info()["license"], "GPL-2.0")
        self.assertEqual(wiki.info()["numbers"], [191, 203])


if __name__ == "__main__":
    unittest.main()
