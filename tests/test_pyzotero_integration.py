"""Offline tests — pyzotero (repo #13) integration."""
from __future__ import annotations

import unittest

from brain import pyzotero_integration as pz

ITEM = {
    "key": "ABCD1234",
    "version": 42,
    "data": {
        "itemType": "journalArticle",
        "title": "Deep learning",
        "creators": [
            {"creatorType": "author", "firstName": "Yann", "lastName": "LeCun"},
            {"creatorType": "author", "name": "CERN Collaboration"},
        ],
        "date": "2015-05-28",
        "DOI": "10.1038/nature14539",
        "url": "https://doi.org/10.1038/nature14539",
        "abstractNote": "Deep learning allows computational models...",
        "publicationTitle": "Nature",
        "volume": "521",
        "issue": "7553",
        "pages": "436-444",
        "tags": [{"tag": "machine learning"}, "deep learning"],
        "collections": ["COLL1"],
    },
}


class FakeZotero:
    def __init__(self, items=None, error=None):
        self.items_data = items or []
        self.error = error
        self.calls = []

    def items(self, limit=25):
        self.calls.append(limit)
        if self.error:
            raise RuntimeError(self.error)
        return self.items_data


class MetadataTests(unittest.TestCase):
    def test_info_honest_blue_oak(self) -> None:
        info = pz.info()
        self.assertEqual(info["number"], 13)
        self.assertEqual(info["repo"], "https://github.com/urschrei/pyzotero")
        self.assertIn("Blue Oak", info["license"])
        self.assertTrue(info["available"])
        self.assertIn("zotero_csl", info["native_tools"])


class NormalizeTests(unittest.TestCase):
    def test_normalize_full(self) -> None:
        rec = pz.normalize_item(ITEM)
        self.assertEqual(rec["key"], "ABCD1234")
        self.assertEqual(rec["item_type"], "journalArticle")
        self.assertEqual(rec["year"], "2015")
        self.assertEqual(rec["doi"], "10.1038/nature14539")
        self.assertEqual(rec["creators"][0]["last"], "LeCun")
        self.assertEqual(rec["creators"][1]["name"], "CERN Collaboration")
        self.assertEqual(rec["tags"], ["machine learning", "deep learning"])

    def test_normalize_flat_and_bad(self) -> None:
        rec = pz.normalize_item({"title": "Flat item", "itemType": "book"})
        self.assertEqual(rec["title"], "Flat item")
        with self.assertRaises(ValueError):
            pz.normalize_item("nope")

    def test_year_absent(self) -> None:
        self.assertEqual(pz.normalize_item({"data": {"title": "x"}})["year"], "")


class CslTests(unittest.TestCase):
    def test_items_to_csl(self) -> None:
        out = pz.items_to_csl([ITEM])
        self.assertTrue(out["ok"])
        item = out["items"][0]
        self.assertEqual(item["type"], "article-journal")
        self.assertEqual(item["DOI"], "10.1038/nature14539")
        self.assertEqual(item["author"][0]["family"], "LeCun")
        self.assertEqual(item["author"][1]["literal"], "CERN Collaboration")
        self.assertEqual(item["issued"]["date-parts"], [[2015]])
        self.assertEqual(item["page"], "436-444")

    def test_csl_skips_bad(self) -> None:
        out = pz.items_to_csl([ITEM, "bad", 42])
        self.assertEqual(out["count"], 1)


class FilterTests(unittest.TestCase):
    def test_filter_by_query_tag_type(self) -> None:
        items = [ITEM, {"key": "B", "data": {"title": "Other", "itemType": "book",
                                             "tags": [{"tag": "history"}]}}]
        self.assertEqual(pz.filter_items(items, query="deep")["count"], 1)
        self.assertEqual(pz.filter_items(items, tag="history")["count"], 1)
        self.assertEqual(pz.filter_items(items, item_type="book")["count"], 1)
        self.assertEqual(pz.filter_items(items, query="zzz")["count"], 0)

    def test_filter_limit(self) -> None:
        items = [ITEM] * 10
        self.assertEqual(pz.filter_items(items, limit=3)["count"], 3)


class NetworkGateTests(unittest.TestCase):
    def test_remote_requires_network_flag(self) -> None:
        out = pz.fetch_items(123)
        self.assertFalse(out["ok"])
        self.assertIn("allow_network=True", out["error"])

    def test_local_requires_local_flag(self) -> None:
        out = pz.local_items(123)
        self.assertFalse(out["ok"])
        self.assertIn("allow_local=True", out["error"])

    def test_remote_with_fake(self) -> None:
        fake = FakeZotero([ITEM])
        out = pz.fetch_items(123, allow_network=True, client=fake, limit=5)
        self.assertTrue(out["ok"])
        self.assertEqual(out["count"], 1)
        self.assertEqual(fake.calls, [5])

    def test_local_with_fake(self) -> None:
        fake = FakeZotero([ITEM])
        out = pz.local_items(123, allow_local=True, client=fake)
        self.assertTrue(out["ok"])
        self.assertEqual(out["source"], "local-desktop-api")

    def test_error_is_structured(self) -> None:
        out = pz.fetch_items(123, allow_network=True, client=FakeZotero(error="403"))
        self.assertFalse(out["ok"])
        self.assertIn("403", out["error"])


class ToolTests(unittest.TestCase):
    def test_tools(self) -> None:
        self.assertFalse(pz.tool_items(1)["ok"])
        self.assertFalse(pz.tool_local(1)["ok"])
        self.assertTrue(pz.tool_csl([ITEM])["ok"])
        self.assertEqual(pz.tool_info()["name"], "pyzotero")


if __name__ == "__main__":
    unittest.main()
