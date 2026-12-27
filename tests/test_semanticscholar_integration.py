"""Offline tests — semanticscholar (repo #8) integration."""
from __future__ import annotations

import unittest

from brain import semanticscholar_integration as s2

PAPER = {
    "paperId": "abc123",
    "title": "Attention Is All You Need",
    "authors": [{"authorId": "1", "name": "Ashish Vaswani"},
                {"authorId": "2", "name": "Noam Shazeer"}],
    "year": 2017,
    "venue": "NeurIPS",
    "citationCount": 100000,
    "referenceCount": 40,
    "externalIds": {"DOI": "10.5555/3295222", "ArXiv": "1706.03762"},
    "url": "https://www.semanticscholar.org/paper/abc123",
    "abstract": "The dominant sequence transduction models...",
    "fieldsOfStudy": ["Computer Science"],
}


class FakePaper:
    def __init__(self, data):
        for k, v in data.items():
            setattr(self, k, v)

    def __getattr__(self, item):
        return None


class FakeClient:
    def __init__(self, paper=None, results=None, error=None):
        self.paper = paper
        self.results = results or []
        self.error = error
        self.calls = []

    def get_paper(self, ident):
        self.calls.append(("get", ident))
        if self.error:
            raise RuntimeError(self.error)
        return FakePaper(self.paper or PAPER)

    def search_paper(self, query, limit=10):
        self.calls.append(("search", query, limit))
        if self.error:
            raise RuntimeError(self.error)
        return self.results


class MetadataTests(unittest.TestCase):
    def test_info(self) -> None:
        info = s2.info()
        self.assertEqual(info["number"], 8)
        self.assertEqual(info["repo"], "https://github.com/danielnsilva/semanticscholar")
        self.assertEqual(info["license"], "MIT")
        self.assertTrue(info["available"])
        self.assertIn("s2_search", info["native_tools"])


class NormalizeTests(unittest.TestCase):
    def test_normalize_dict(self) -> None:
        rec = s2.normalize_paper(PAPER)
        self.assertEqual(rec["paper_id"], "abc123")
        self.assertEqual(rec["year"], 2017)
        self.assertEqual(rec["citation_count"], 100000)
        self.assertEqual(rec["doi"], "10.5555/3295222")
        self.assertEqual(rec["authors"][1]["name"], "Noam Shazeer")

    def test_normalize_object(self) -> None:
        rec = s2.normalize_paper(FakePaper(PAPER))
        self.assertEqual(rec["title"], "Attention Is All You Need")

    def test_normalize_minimal_and_bad(self) -> None:
        rec = s2.normalize_paper({"paperId": "x"})
        self.assertEqual(rec["year"], 0)
        self.assertEqual(rec["authors"], [])
        with self.assertRaises(ValueError):
            s2.normalize_paper("nope")

    def test_author_objects(self) -> None:
        rec = s2.normalize_paper({"paperId": "x", "authors": [FakePaper({"name": "Obj Author"})]})
        self.assertEqual(rec["authors"][0]["name"], "Obj Author")


class RankTests(unittest.TestCase):
    def test_rank_by_citations(self) -> None:
        papers = [
            {"paperId": "a", "citationCount": 5, "year": 2020},
            {"paperId": "b", "citationCount": 500, "year": 2010},
        ]
        out = s2.rank_papers(papers)
        self.assertEqual(out["papers"][0]["paper_id"], "b")

    def test_rank_by_year(self) -> None:
        papers = [
            {"paperId": "a", "citationCount": 5, "year": 2020},
            {"paperId": "b", "citationCount": 500, "year": 2010},
        ]
        out = s2.rank_papers(papers, key="year")
        self.assertEqual(out["papers"][0]["paper_id"], "a")

    def test_rank_skips_bad_items(self) -> None:
        out = s2.rank_papers([PAPER, "bad", 42])
        self.assertEqual(out["count"], 1)


class CslTests(unittest.TestCase):
    def test_to_csl(self) -> None:
        out = s2.to_csl([s2.normalize_paper(PAPER)])
        self.assertTrue(out["ok"])
        item = out["items"][0]
        self.assertEqual(item["id"], "abc123")
        self.assertEqual(item["DOI"], "10.5555/3295222")
        self.assertEqual(item["author"][0]["literal"], "Ashish Vaswani")
        self.assertEqual(item["issued"]["date-parts"], [[2017]])


class NetworkGateTests(unittest.TestCase):
    def test_get_paper_requires_optin(self) -> None:
        out = s2.get_paper("abc123")
        self.assertFalse(out["ok"])
        self.assertIn("allow_network=True", out["error"])

    def test_search_requires_optin(self) -> None:
        out = s2.search("transformers")
        self.assertFalse(out["ok"])
        self.assertIn("allow_network", out["error"])

    def test_short_query(self) -> None:
        self.assertFalse(s2.search("x", allow_network=True)["ok"])

    def test_search_with_fake(self) -> None:
        fake = FakeClient(results=[FakePaper(PAPER)])
        out = s2.search("transformers", limit=3, allow_network=True, client=fake)
        self.assertTrue(out["ok"])
        self.assertEqual(out["count"], 1)
        self.assertEqual(out["papers"][0]["paper_id"], "abc123")
        self.assertEqual(fake.calls[0], ("search", "transformers", 3))

    def test_search_caps_limit(self) -> None:
        fake = FakeClient(results=[])
        s2.search("q" * 3, limit=9999, allow_network=True, client=fake)
        self.assertEqual(fake.calls[0][2], s2.MAX_LIMIT)

    def test_get_with_fake_and_error(self) -> None:
        fake = FakeClient()
        out = s2.get_paper("abc123", allow_network=True, client=fake)
        self.assertTrue(out["ok"])
        self.assertEqual(out["title"], "Attention Is All You Need")
        err = s2.get_paper("abc123", allow_network=True, client=FakeClient(error="429"))
        self.assertFalse(err["ok"])
        self.assertIn("429", err["error"])

    def test_empty_id(self) -> None:
        self.assertFalse(s2.get_paper("")["ok"])


class ToolTests(unittest.TestCase):
    def test_tools(self) -> None:
        self.assertFalse(s2.tool_paper("x")["ok"])
        self.assertFalse(s2.tool_search("xx")["ok"])
        self.assertTrue(s2.tool_rank([PAPER])["ok"])
        self.assertEqual(s2.tool_info()["name"], "semanticscholar")


if __name__ == "__main__":
    unittest.main()
