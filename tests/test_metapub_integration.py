"""Offline tests — metapub (repo #5) PubMed integration."""
from __future__ import annotations

import unittest

from brain import metapub_integration as mp

ARTICLE_DICT = {
    "pmid": "12345678",
    "title": "A study of things",
    "journal": "Journal of Tests",
    "year": "2021",
    "volume": "12",
    "issue": "3",
    "pages": "100-110",
    "doi": "10.1000/test.2021",
    "authors": [
        {"name": "Ada Lovelace", "last": "Lovelace", "first": "Ada"},
        {"name": "Alan Turing", "last": "Turing", "first": "Alan M."},
    ],
    "abstract": "We test everything.",
}


class FakeArticle:
    def __init__(self, data):
        self._data = data

    def to_dict(self):
        return self._data


class FakeFetcher:
    def __init__(self, data=None, error=None):
        self.data = data
        self.error = error
        self.calls = []

    def article_by_pmid(self, pmid):
        self.calls.append(pmid)
        if self.error:
            raise RuntimeError(self.error)
        return FakeArticle(self.data)


class MetadataTests(unittest.TestCase):
    def test_info_honest_apache(self) -> None:
        info = mp.info()
        self.assertEqual(info["number"], 5)
        self.assertEqual(info["repo"], "https://github.com/metapub/metapub")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertIn("Apache-2.0", info["license_verified"])
        self.assertTrue(info["available"])
        self.assertIn("fetch_article", info["ops"])


class ParseTests(unittest.TestCase):
    def test_parse_mixed_text(self) -> None:
        out = mp.parse_pmid_list("PMID: 123, 456\n789 and 123 again")
        self.assertTrue(out["ok"])
        self.assertEqual(out["pmids"], [123, 456, 789])

    def test_parse_rejects_non_string_and_caps(self) -> None:
        self.assertFalse(mp.parse_pmid_list(None)["ok"])
        out = mp.parse_pmid_list(" ".join(str(i) for i in range(1, 40)), limit=5)
        self.assertEqual(out["count"], 5)

    def test_chunk(self) -> None:
        out = mp.chunk_pmids(list(range(1, 8)), size=3)
        self.assertTrue(out["ok"])
        self.assertEqual(out["batches"], [[1, 2, 3], [4, 5, 6], [7]])

    def test_chunk_rejects_bad(self) -> None:
        self.assertFalse(mp.chunk_pmids(["abc"])["ok"])
        self.assertFalse(mp.chunk_pmids([0])["ok"])


class NormalizeTests(unittest.TestCase):
    def test_normalize_article(self) -> None:
        rec = mp.normalize_article(ARTICLE_DICT)
        self.assertEqual(rec["pmid"], "12345678")
        self.assertEqual(rec["year"], "2021")
        self.assertEqual(rec["authors"][0]["last"], "Lovelace")
        self.assertEqual(len(rec["authors"]), 2)

    def test_normalize_from_object(self) -> None:
        rec = mp.normalize_article(FakeArticle(ARTICLE_DICT))
        self.assertEqual(rec["title"], "A study of things")

    def test_normalize_rejects_bad(self) -> None:
        with self.assertRaises(ValueError):
            mp.normalize_article("nope")
        with self.assertRaises(ValueError):
            mp.normalize_article([1, 2])

    def test_author_strings_and_pubdate_year(self) -> None:
        rec = mp.normalize_article({
            "pmid": "1", "authors": "Solo Author", "pubdate": "Published 2019 May",
        })
        self.assertEqual(rec["authors"][0]["name"], "Solo Author")
        self.assertEqual(rec["year"], "2019")


class CitationTests(unittest.TestCase):
    def test_apa(self) -> None:
        rec = mp.normalize_article(ARTICLE_DICT)
        out = mp.format_citation(rec, "apa")
        self.assertTrue(out["ok"])
        self.assertIn("Lovelace, A.", out["citation"])
        self.assertIn("& Turing, A.", out["citation"])
        self.assertIn("(2021)", out["citation"])
        self.assertIn("10.1000/test.2021", out["citation"])

    def test_ieee(self) -> None:
        rec = mp.normalize_article(ARTICLE_DICT)
        out = mp.format_citation(rec, "ieee")
        self.assertIn("A. Lovelace", out["citation"])
        self.assertIn("pp. 100-110", out["citation"])

    def test_no_year_no_authors(self) -> None:
        out = mp.format_citation({"title": "Lonely"}, "apa")
        self.assertIn("Anon.", out["citation"])
        self.assertIn("(n.d.)", out["citation"])


class NetworkGateTests(unittest.TestCase):
    def test_fetch_requires_network(self) -> None:
        out = mp.fetch_article(123)
        self.assertFalse(out["ok"])
        self.assertIn("allow_network=True", out["error"])

    def test_fetch_validates_pmid(self) -> None:
        self.assertFalse(mp.fetch_article("abc", allow_network=True)["ok"])
        self.assertFalse(mp.fetch_article(-5, allow_network=True)["ok"])

    def test_fetch_with_fake(self) -> None:
        fake = FakeFetcher(ARTICLE_DICT)
        out = mp.fetch_article(123, allow_network=True, fetcher=fake)
        self.assertTrue(out["ok"])
        self.assertEqual(out["title"], "A study of things")
        self.assertEqual(fake.calls, ["123"])

    def test_fetch_failure_structured(self) -> None:
        out = mp.fetch_article(123, allow_network=True, fetcher=FakeFetcher(error="down"))
        self.assertFalse(out["ok"])
        self.assertIn("down", out["error"])

    def test_fetch_many_requires_network(self) -> None:
        out = mp.fetch_many([1, 2, 3])
        self.assertFalse(out["ok"])
        self.assertEqual(out["planned_count"], 3)

    def test_fetch_many_with_fake(self) -> None:
        fake = FakeFetcher(ARTICLE_DICT)
        out = mp.fetch_many([1, 2], allow_network=True, fetcher=fake, batch_size=1)
        self.assertTrue(out["ok"])
        self.assertEqual(out["fetched"], 2)
        self.assertEqual(fake.calls, ["1", "2"])


class ToolAdapterTests(unittest.TestCase):
    def test_tools(self) -> None:
        self.assertTrue(mp.tool_parse("11 22")["ok"])
        self.assertTrue(mp.tool_chunk([1, 2])["ok"])
        self.assertTrue(mp.tool_cite(mp.normalize_article(ARTICLE_DICT))["ok"])
        self.assertFalse(mp.tool_fetch(1)["ok"])
        self.assertEqual(mp.tool_info()["name"], "metapub")


if __name__ == "__main__":
    unittest.main()
