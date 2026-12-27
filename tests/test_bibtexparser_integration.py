"""Offline tests — bibtexparser (repo #9) native integration."""
from __future__ import annotations

import unittest

from brain import bibtexparser_integration as bp

SAMPLE = """@article{knuth1984,
  title = {Literate Programming},
  author = {Knuth, Donald E.},
  journal = {The Computer Journal},
  year = {1984},
  doi = {10.1093/comjnl/27.2.97}
}

@book{lamport1994,
  title = {LaTeX: A Document Preparation System},
  author = {Lamport, Leslie},
  year = {1994},
  publisher = {Addison-Wesley}
}
"""


class MetadataTests(unittest.TestCase):
    def test_info_is_honest(self) -> None:
        info = bp.info()
        self.assertEqual(info["number"], 9)
        self.assertEqual(info["repo"], "https://github.com/sciunto-org/python-bibtexparser")
        self.assertTrue(info["available"])
        self.assertEqual(info["pinned_version"], "2.1.0")
        self.assertIn("parse", info["ops"])
        self.assertTrue(info["offline"])


class ParseTests(unittest.TestCase):
    def test_parse_two_entries(self) -> None:
        out = bp.parse(SAMPLE)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 2)
        first = out["entries"][0]
        self.assertEqual(first["key"], "knuth1984")
        self.assertEqual(first["entry_type"], "article")
        self.assertEqual(first["fields"]["title"], "Literate Programming")
        self.assertEqual(first["fields"]["doi"], "10.1093/comjnl/27.2.97")

    def test_parse_rejects_bad_input(self) -> None:
        self.assertFalse(bp.parse(None)["ok"])
        self.assertFalse(bp.parse(123)["ok"])
        self.assertIn("too large", bp.parse("x" * (bp.MAX_TEXT + 1))["error"])

    def test_parse_handles_malformed_bibtex(self) -> None:
        out = bp.parse("@article{broken, title = }")
        self.assertIn("ok", out)
        self.assertTrue(out["ok"] or out["failed_blocks"] >= 1)

    def test_parse_caps_entries(self) -> None:
        many = "\n".join(
            f"@misc{{k{i}, title = {{T{i}}}}}" for i in range(20))
        out = bp.parse(many, max_entries=5)
        self.assertEqual(out["count"], 5)


class DumpTests(unittest.TestCase):
    def test_roundtrip_parse_dump_parse(self) -> None:
        parsed = bp.parse(SAMPLE)
        dumped = bp.dump(parsed["entries"])
        self.assertTrue(dumped["ok"], dumped)
        self.assertIn("@article{knuth1984", dumped["bibtex"])
        again = bp.parse(dumped["bibtex"])
        self.assertEqual(again["count"], 2)
        self.assertEqual(again["entries"][1]["fields"]["title"],
                         "LaTeX: A Document Preparation System")

    def test_dump_validation_errors(self) -> None:
        self.assertFalse(bp.dump("nope")["ok"])
        self.assertFalse(bp.dump([{"key": ""}])["ok"])
        self.assertFalse(bp.dump([{"key": "k", "fields": "bad"}])["ok"])
        self.assertFalse(bp.dump([{"key": f"k{i}"} for i in range(bp.MAX_ENTRIES + 1)])["ok"])

    def test_dump_normalises_entry_type(self) -> None:
        out = bp.dump([{"key": "x1", "entry_type": "ARTICLE", "fields": {"Title": "T"}}])
        self.assertTrue(out["ok"])
        self.assertIn("@article{x1", out["bibtex"])
        self.assertIn("title = {T}", out["bibtex"])


class CslTests(unittest.TestCase):
    def test_to_csl_maps_fields_and_authors(self) -> None:
        parsed = bp.parse(SAMPLE)
        out = bp.to_csl(parsed["entries"])
        self.assertTrue(out["ok"])
        self.assertEqual(out["count"], 2)
        knuth = out["items"][0]
        self.assertEqual(knuth["id"], "knuth1984")
        self.assertEqual(knuth["type"], "article-journal")
        self.assertEqual(knuth["DOI"], "10.1093/comjnl/27.2.97")
        self.assertEqual(knuth["issued"]["date-parts"][0], [1984])
        self.assertEqual(knuth["author"][0]["family"], "Knuth")
        self.assertEqual(knuth["author"][0]["given"], "Donald E.")
        book = out["items"][1]
        self.assertEqual(book["type"], "book")
        self.assertEqual(book["publisher"], "Addison-Wesley")

    def test_author_without_comma(self) -> None:
        out = bp.to_csl([{"key": "a1", "entry_type": "misc",
                          "fields": {"author": "Donald Knuth and Leslie Lamport"}}])
        authors = out["items"][0]["author"]
        self.assertEqual(authors[0]["family"], "Knuth")
        self.assertEqual(authors[0]["given"], "Donald")
        self.assertEqual(authors[1]["family"], "Lamport")


class SearchTests(unittest.TestCase):
    def setUp(self) -> None:
        self.entries = bp.parse(SAMPLE)["entries"]

    def test_search_by_title_word(self) -> None:
        out = bp.search(self.entries, "literate")
        self.assertEqual(out["count"], 1)
        self.assertEqual(out["entries"][0]["key"], "knuth1984")

    def test_search_by_key_and_field_filter(self) -> None:
        # keys always participate in matching (documented behaviour)
        self.assertEqual(bp.search(self.entries, "lamport")["count"], 1)
        self.assertEqual(bp.search(self.entries, "addison", fields=["publisher"])["count"], 1)
        self.assertEqual(bp.search(self.entries, "addison", fields=["title"])["count"], 0)
        self.assertEqual(bp.search(self.entries, "1994", fields=["year"])["count"], 1)

    def test_search_requires_query(self) -> None:
        self.assertFalse(bp.search(self.entries, "")["ok"])


class ToolAdapterTests(unittest.TestCase):
    def test_tools_delegate(self) -> None:
        self.assertTrue(bp.tool_parse(SAMPLE)["ok"])
        self.assertTrue(bp.tool_to_csl(bp.tool_parse(SAMPLE)["entries"])["ok"])
        self.assertEqual(bp.tool_info()["name"], "bibtexparser")


if __name__ == "__main__":
    unittest.main()
