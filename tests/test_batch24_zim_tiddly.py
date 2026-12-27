"""Offline tests — batch 24 (Zim wiki #207, TiddlyWiki5 #192)."""
from __future__ import annotations

import json
import unittest

from brain import tiddlywiki_integration as tw
from brain import zim_integration as zim

ZIM_PAGE = """====== My Notebook ======

Some **bold** text with a //link//.

=== Tasks ===

* [ ] write report
* [x] send email
* plain bullet

See [[Projects/OKTIMAS|the project]] and [[Notes]].
"""

TID = """title: HelloWorld
type: text/vnd.tiddlywiki
tags: demo [[project]] [[oktimas]]
created: 20240101120000000
modified: 20240102120000000

This is the **body** of the tiddler.
"""

STORE = {"tiddlers": {
    "A": {"title": "A", "tags": "[demo]", "text": "alpha", "modified": "20240103"},
    "B": {"title": "B", "tags": "demo oktimas", "text": "beta"},
    "C": {"title": "C", "text": "gamma"},
}}


class ZimTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = zim.parse_page(ZIM_PAGE)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["heading_count"], 2)
        self.assertEqual(out["headings"][0]["text"], "My Notebook")
        self.assertEqual(out["headings"][1]["level"], 4)  # Zim: '===' -> H4
        self.assertEqual(out["todos_open"], 1)
        self.assertEqual(out["todos_done"], 1)
        self.assertEqual(out["bullets"], 1)
        self.assertIn("Projects/OKTIMAS", out["links"])
        self.assertIn("Notes", out["links"])
        self.assertGreater(out["words"], 10)

    def test_errors(self) -> None:
        self.assertFalse(zim.parse_page(None)["ok"])


class TiddlyWikiTests(unittest.TestCase):
    def test_parse_tid(self) -> None:
        out = tw.parse_tid(TID)
        self.assertTrue(out["ok"], out)
        tiddler = out["tiddler"]
        self.assertEqual(tiddler["title"], "HelloWorld")
        self.assertEqual(tiddler["type"], "text/vnd.tiddlywiki")
        self.assertIn("project", tiddler["tags"])
        self.assertIn("body", tiddler["text"])

    def test_parse_store_and_tags(self) -> None:
        out = tw.parse_store(json.dumps(STORE))
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 3)
        titles = {t["title"] for t in out["tiddlers"]}
        self.assertEqual(titles, {"A", "B", "C"})
        cloud = tw.tag_cloud(out["tiddlers"])
        tags = {row["tag"]: row["count"] for row in cloud["tags"]}
        self.assertEqual(tags["demo"], 2)
        self.assertEqual(cloud["tags"][0]["tag"], "demo")

    def test_errors(self) -> None:
        self.assertFalse(tw.parse_tid("no title here")["ok"])
        self.assertFalse(tw.parse_store("not json")["ok"])
        self.assertFalse(tw.tag_cloud("nope")["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertEqual(zim.info()["license"], "GPL-2.0")
        self.assertIn("NOASSERTION", tw.info()["license"])


if __name__ == "__main__":
    unittest.main()
