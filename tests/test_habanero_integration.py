"""Offline end-to-end tests — habanero (repo #3) native Crossref integration."""
from __future__ import annotations

import os
import unittest

from brain import habanero_integration as hb


SAMPLE = {
    "DOI": "10.1038/nature14539",
    "title": ["Deep learning"],
    "author": [
        {"given": "Yann", "family": "LeCun"},
        {"given": "Yoshua", "family": "Bengio"},
        {"given": "Geoffrey", "family": "Hinton"},
    ],
    "published-print": {"date-parts": [[2015, 5, 28]]},
    "container-title": ["Nature"],
    "publisher": "Springer Science and Business Media LLC",
    "type": "journal-article",
    "is-referenced-by-count": 50000,
    "URL": "https://doi.org/10.1038/nature14539",
}


class FakeClient:
    def __init__(self, payload=None, error=None):
        self.payload = payload
        self.error = error
        self.calls = []

    def works(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise RuntimeError(self.error)
        return self.payload


class HabaneroMetadataTests(unittest.TestCase):
    def test_metadata_is_honest_and_mit(self) -> None:
        info = hb.info()
        self.assertEqual(info["number"], 3)
        self.assertEqual(info["repo"], "https://github.com/sckott/habanero")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("MIT", info["license_verified"])
        self.assertEqual(info["pinned_version"], "2.9.2")
        self.assertTrue(info["available"])
        self.assertIn("search", info["ops"])
        self.assertIn("habanero_search", info["native_tools"])

    def test_no_secret_fields_leak(self) -> None:
        blob = repr(hb.info()).lower()
        for needle in ("api_key", "token", "password"):
            self.assertNotIn(needle, blob)


class ParseWorkTests(unittest.TestCase):
    def test_parse_full_work(self) -> None:
        work = hb.parse_work(SAMPLE)
        self.assertEqual(work["doi"], "10.1038/nature14539")
        self.assertEqual(work["title"], "Deep learning")
        self.assertEqual(work["year"], "2015")
        self.assertEqual(work["container"], "Nature")
        self.assertEqual(work["cited_by"], 50000)
        self.assertEqual(len(work["authors"]), 3)
        self.assertEqual(work["authors"][0]["family"], "LeCun")
        self.assertEqual(work["authors"][0]["name"], "Yann LeCun")

    def test_parse_minimal_and_bad_input(self) -> None:
        work = hb.parse_work({})
        self.assertEqual(work["title"], "")
        self.assertEqual(work["authors"], [])
        with self.assertRaises(ValueError):
            hb.parse_work(["not", "a", "mapping"])

    def test_parse_handles_org_author_and_bad_dates(self) -> None:
        work = hb.parse_work({
            "author": [{"name": "CERN Collaboration"}, {"family": "Smith", "given": "A."}],
            "issued": {"date-parts": [[]]},
            "title": "Plain title string",
        })
        self.assertEqual(work["authors"][0]["name"], "CERN Collaboration")
        self.assertEqual(work["authors"][1]["family"], "Smith")
        self.assertEqual(work["title"], "Plain title string")
        self.assertEqual(work["year"], "")


class CitationTests(unittest.TestCase):
    def test_apa_citation(self) -> None:
        work = hb.parse_work(SAMPLE)
        out = hb.format_citation(work, "apa")
        self.assertTrue(out["ok"])
        self.assertIn("LeCun, Y.", out["citation"])
        self.assertIn("(2015)", out["citation"])
        self.assertIn("Deep learning", out["citation"])
        self.assertIn("doi.org/10.1038/nature14539", out["citation"])

    def test_ieee_and_fallback_style(self) -> None:
        work = hb.parse_work(SAMPLE)
        ieee = hb.format_citation(work, "ieee")
        self.assertIn("Y. LeCun", ieee["citation"])
        unknown = hb.format_citation(work, "chicago")
        self.assertEqual(unknown["style"], "chicago")
        self.assertIn("Deep learning", unknown["citation"])

    def test_citation_without_authors_or_year(self) -> None:
        out = hb.format_citation({"title": "Lonely paper"}, "apa")
        self.assertIn("Anon.", out["citation"])
        self.assertIn("(n.d.)", out["citation"])

    def test_bibtex(self) -> None:
        work = hb.parse_work(SAMPLE)
        out = hb.to_bibtex(work)
        self.assertTrue(out["ok"])
        self.assertIn("@article{", out["bibtex"])
        self.assertIn("doi = {10.1038/nature14539}", out["bibtex"])
        self.assertIn("author = {Yann LeCun and Yoshua Bengio and Geoffrey Hinton}", out["bibtex"])


class NetworkGateTests(unittest.TestCase):
    def test_search_requires_explicit_network_optin(self) -> None:
        out = hb.search("deep learning")
        self.assertFalse(out["ok"])
        self.assertIn("allow_network=True", out["error"])
        self.assertEqual(out.get("works"), None)

    def test_get_work_requires_network(self) -> None:
        out = hb.get_work("10.1038/nature14539")
        self.assertFalse(out["ok"])
        self.assertIn("allow_network", out["error"])

    def test_short_query_rejected_before_network(self) -> None:
        out = hb.search("x", allow_network=True)
        self.assertFalse(out["ok"])
        self.assertIn("2 characters", out["error"])

    def test_search_with_injected_client(self) -> None:
        client = FakeClient({"message": {"total-results": 1, "items": [SAMPLE]}})
        out = hb.search("deep learning", rows=5, allow_network=True, client=client)
        self.assertTrue(out["ok"])
        self.assertEqual(out["returned"], 1)
        self.assertEqual(out["works"][0]["doi"], "10.1038/nature14539")
        self.assertEqual(client.calls[0]["query"], "deep learning")
        self.assertEqual(client.calls[0]["rows"], 5)

    def test_rows_are_capped(self) -> None:
        client = FakeClient({"message": {"items": []}})
        hb.search("deep learning", rows=10_000, allow_network=True, client=client)
        self.assertEqual(client.calls[0]["rows"], hb.MAX_ROWS)

    def test_client_failure_returns_structured_error(self) -> None:
        client = FakeClient(error="boom")
        out = hb.search("deep learning", allow_network=True, client=client)
        self.assertFalse(out["ok"])
        self.assertIn("boom", out["error"])


class ToolAdapterTests(unittest.TestCase):
    def test_tool_cite_offline(self) -> None:
        out = hb.tool_cite(title="Test paper", authors=[{"given": "A.", "family": "B"}],
                           year="2020", doi="10.1/x")
        self.assertTrue(out["ok"])
        self.assertIn("Test paper", out["citation"])

    def test_tool_info(self) -> None:
        self.assertEqual(hb.tool_info()["name"], "habanero")

    @unittest.skipUnless(os.getenv("OKTIMAS_LIVE_TESTS") == "1", "set OKTIMAS_LIVE_TESTS=1")
    def test_live_crossref_search(self) -> None:
        out = hb.search("deep learning", rows=1, allow_network=True)
        self.assertTrue(out["ok"], out)
        self.assertGreaterEqual(out["total"], 1)


if __name__ == "__main__":
    unittest.main()
