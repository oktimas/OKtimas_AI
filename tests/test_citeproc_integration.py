"""Offline tests — citeproc-py (repo #10) integration, real rendering."""
from __future__ import annotations

import unittest

from brain import citeproc_integration as cp

ITEMS = [
    {
        "id": "lecun2015", "type": "article-journal", "title": "Deep learning",
        "author": [{"family": "LeCun", "given": "Yann"},
                   {"family": "Bengio", "given": "Yoshua"}],
        "issued": {"date-parts": [[2015]]}, "container-title": "Nature",
        "DOI": "10.1038/nature14539",
    },
    {
        "id": "lamport1994", "type": "book", "title": "LaTeX: A Document Preparation System",
        "author": [{"family": "Lamport", "given": "Leslie"}],
        "issued": {"date-parts": [[1994]]},
    },
]


class MetadataTests(unittest.TestCase):
    def test_info_and_bundled_style(self) -> None:
        info = cp.info()
        self.assertEqual(info["number"], 10)
        self.assertEqual(info["repo"], "https://github.com/citeproc-py/citeproc-py")
        self.assertEqual(info["license"], "BSD-2-Clause")
        self.assertTrue(info["available"])
        self.assertTrue(info["default_style_present"])
        self.assertIn("citeproc_bibliography", info["native_tools"])


class ValidateTests(unittest.TestCase):
    def test_valid_items(self) -> None:
        out = cp.validate_items(ITEMS)
        self.assertTrue(out["ok"])
        self.assertEqual(out["count"], 2)

    def test_problems_are_reported(self) -> None:
        out = cp.validate_items([{"type": "book", "title": "no id"},
                                 {"id": "x", "title": "no type"},
                                 {"id": "y", "type": "book"},
                                 "bad"])
        self.assertFalse(out["ok"])
        self.assertGreaterEqual(len(out["problems"]), 4)

    def test_not_a_list(self) -> None:
        self.assertFalse(cp.validate_items({"id": "x"})["ok"])


class RenderTests(unittest.TestCase):
    def test_real_bibliography(self) -> None:
        out = cp.render_bibliography(ITEMS)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 2)
        text = " ".join(out["entries"])
        self.assertIn("LeCun", text)
        self.assertIn("(2015)", text)
        self.assertIn("Deep learning", text)
        self.assertIn("10.1038/nature14539", text)
        self.assertIn("Lamport", text)

    def test_subset_and_order(self) -> None:
        out = cp.render_bibliography(ITEMS, ids=["lamport1994"])
        self.assertEqual(out["count"], 1)
        self.assertIn("Lamport", out["entries"][0])

    def test_invalid_items_refused(self) -> None:
        out = cp.render_bibliography([{"title": "no id"}])
        self.assertFalse(out["ok"])
        self.assertIn("problems", out)

    def test_missing_style_is_structured_error(self) -> None:
        out = cp.render_bibliography(ITEMS, style_path="Z:/nope/style.csl")
        self.assertFalse(out["ok"])
        self.assertIn("not found", out["error"])

    def test_non_csl_extension_refused(self) -> None:
        out = cp.render_bibliography(ITEMS, style_path="requirements.txt")
        self.assertFalse(out["ok"])
        self.assertTrue("must be a .csl" in out["error"] or "not found" in out["error"])


class ToolTests(unittest.TestCase):
    def test_tools(self) -> None:
        self.assertTrue(cp.tool_validate(ITEMS)["ok"])
        self.assertTrue(cp.tool_bibliography(ITEMS)["ok"])
        self.assertEqual(cp.tool_info()["name"], "citeproc-py")


if __name__ == "__main__":
    unittest.main()
