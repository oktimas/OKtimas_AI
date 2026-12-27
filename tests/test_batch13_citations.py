"""Offline tests — batch 13 (Zotero items #229, Better BibTeX #230)."""
from __future__ import annotations

import unittest

from brain import betterbibtex_integration as bbt
from brain import zotero_item_integration as zot

ITEMS = [
    {"key": "A1", "itemType": "journalArticle", "title": "Deep learning for all",
     "creators": [{"lastName": "Ali", "firstName": "Hassan"},
                  {"lastName": "Khan", "firstName": "Sara"}],
     "date": "2010", "DOI": "10.1000/xyz", "publicationTitle": "Journal of AI",
     "tags": [{"tag": "ai"}]},
    {"key": "A2", "itemType": "book", "title": "Another book",
     "creators": [{"lastName": "Müller", "firstName": "Anna"}], "date": "2015-04"},
    {"key": "A3", "itemType": "journalArticle", "title": "Deep learning for all",
     "creators": [{"lastName": "Ali", "firstName": "Hassan"}], "DOI": "10.1000/xyz"},
]


class ZoteroTests(unittest.TestCase):
    def test_parse(self) -> None:
        out = zot.parse_items(ITEMS)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 3)
        rec = out["items"][0]
        self.assertEqual(rec["item_type"], "journalArticle")
        self.assertEqual(rec["creators"], ["Ali, Hassan", "Khan, Sara"])
        self.assertEqual(rec["doi"], "10.1000/xyz")
        self.assertEqual(rec["year"], "2010")
        self.assertEqual(rec["tags"], ["ai"])

    def test_parse_single_and_errors(self) -> None:
        out = zot.parse_items(ITEMS[1])
        self.assertEqual(out["count"], 1)
        self.assertFalse(zot.parse_items("nope")["ok"])
        self.assertFalse(zot.parse_items(42)["ok"])

    def test_duplicates(self) -> None:
        out = zot.duplicates(ITEMS)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 1)
        self.assertIn("doi:10.1000/xyz", out["duplicates"][0]["match"])
        self.assertEqual(len(out["duplicates"][0]["items"]), 2)


class BetterBibtexTests(unittest.TestCase):
    def test_citekey(self) -> None:
        out = bbt.citekey(ITEMS[0])
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["key"], "ali2010")

    def test_citekey_diacritics(self) -> None:
        out = bbt.citekey(ITEMS[1])
        self.assertEqual(out["key"], "muller2015")

    def test_assign_keys(self) -> None:
        items = [ITEMS[0], dict(ITEMS[0], key="B1"), dict(ITEMS[0], key="B2")]
        out = bbt.assign_keys(items)
        self.assertTrue(out["ok"])
        keys = [row["key"] for row in out["keys"]]
        self.assertEqual(keys[0], "ali2010")
        self.assertEqual(keys[1], "ali2010a")
        self.assertEqual(keys[2], "ali2010b")

    def test_entry(self) -> None:
        out = bbt.bibtex_entry(ITEMS[0])
        self.assertTrue(out["ok"], out)
        entry = out["entry"]
        self.assertTrue(entry.startswith("@article{ali2010,"))
        self.assertIn("author = {Ali, Hassan and Khan, Sara}", entry)
        self.assertIn("doi = {10.1000/xyz}", entry)
        book = bbt.bibtex_entry(ITEMS[1])
        self.assertTrue(book["entry"].startswith("@book{muller2015,"))

    def test_entry_errors(self) -> None:
        self.assertFalse(bbt.bibtex_entry("bad")["ok"])
        self.assertFalse(bbt.bibtex_entry({})["ok"])


class MetadataTests(unittest.TestCase):
    def test_licenses(self) -> None:
        self.assertIn("none declared", zot.info()["license"])
        self.assertEqual(bbt.info()["license"], "MIT")


if __name__ == "__main__":
    unittest.main()
