"""Tests for the 650d vendor / capability tier (facts read from real clones).

No mocks: the index is built from clones on disk by
`scripts/build_vendor_index.py`; these tests prove the module reports facts and
never invents a licence.

Run: python -m unittest tests.test_vendor_tier -v
"""
from __future__ import annotations

import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_vendor_tier as vt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
INDEX_FILE = ROOT / "brain" / "data" / "empire_vendor_650d.json"


class IndexTests(unittest.TestCase):
    def setUp(self):
        self.idx = vt.vendor_index()

    def test_index_exists_and_is_big_enough(self):
        self.assertTrue(INDEX_FILE.exists(), "run scripts/build_vendor_index.py")
        self.assertGreaterEqual(self.idx.get("count", 0), 400)
        self.assertGreaterEqual(len(self.idx.get("repos") or {}), 400)

    def test_every_record_has_the_documented_keys(self):
        keys = ("slug", "clone_dir", "clone_phase", "available_locally",
                "license", "license_file", "license_confidence", "vendoring",
                "language", "file_count", "size_kb", "manifests", "entrypoints",
                "readme", "readme_heading", "user_num", "domain")
        for slug, rec in self.idx["repos"].items():
            for key in keys:
                self.assertIn(key, rec, f"{slug}:{key}")

    def test_license_is_never_invented(self):
        """unknown confidence means no licence text was found: empty fields."""
        for slug, rec in self.idx["repos"].items():
            if rec["license_confidence"] == "unknown":
                self.assertEqual(rec["license"], "", slug)
                self.assertEqual(rec["license_file"], "", slug)
                self.assertEqual(rec["vendoring"], "unknown", slug)
            else:
                self.assertEqual(rec["license_confidence"], "text-match", slug)
                self.assertTrue(rec["license"], slug)
                self.assertTrue(rec["license_file"], slug)

    def test_vendoring_class_is_known(self):
        for slug, rec in self.idx["repos"].items():
            self.assertIn(rec["vendoring"], vt.CLASSES, slug)

    def test_metadata_only_clone_is_marked_not_local(self):
        for slug, rec in self.idx["repos"].items():
            if rec["clone_phase"] == "metadata":
                self.assertFalse(rec["available_locally"], slug)
                self.assertTrue(rec.get("read_error"), slug)


class LookupTests(unittest.TestCase):
    def test_lookup_finds_a_real_repo(self):
        rec = vt.vendor_lookup("actions/checkout")
        self.assertIsNotNone(rec)
        self.assertEqual(rec["slug"], "actions/checkout")
        self.assertIn("OKTIMAS_REPOS", rec["clone_dir"])
        self.assertIn("actions__checkout", rec["clone_dir"])

    def test_lookup_is_case_insensitive_and_missing_safe(self):
        self.assertIsNotNone(vt.vendor_lookup("ACTIONS/CHECKOUT"))
        self.assertIsNone(vt.vendor_lookup("no/such-repo-xyz"))

    def test_summary_adds_up(self):
        s = vt.vendor_summary()
        self.assertEqual(s["repos"], len(vt.vendor_index()["repos"]))
        self.assertEqual(sum(s["by_class"].values()), s["repos"])
        self.assertGreaterEqual(sum(s["by_language"].values()), 1)

    def test_gaps_are_honest(self):
        gaps = vt.vendor_gaps(limit=5)
        for g in gaps:
            self.assertFalse(vt.vendor_lookup(g["slug"])["available_locally"])


class ToolTests(unittest.TestCase):
    def test_tool_actions(self):
        self.assertTrue(vt.tool_empire_vendor("summary")["ok"])
        self.assertTrue(vt.tool_empire_vendor("lookup", slug="actions/checkout")["ok"])
        listed = vt.tool_empire_vendor("list", klass="public-domain", limit=3)
        self.assertTrue(listed["ok"])
        for row in listed["rows"]:
            self.assertEqual(row["vendoring"], "public-domain")
        self.assertTrue(vt.tool_empire_vendor("gaps", limit=3)["ok"])

    def test_tool_is_json_serialisable(self):
        json.dumps(vt.tool_empire_vendor("summary"))
        json.dumps(vt.tool_empire_vendor("list", limit=5))


if __name__ == "__main__":
    unittest.main(verbosity=2)
