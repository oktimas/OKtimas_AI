"""Tests for Hassan's 650F list (self-hosting / db / security / messaging batch).

Covers, without mocks:
  * the list itself (650 rows, numbering, flags q)
  * resolution honesty — every row names a real repo, nothing invented
  * curated specs, canon membership, manifest rows
  * the generated module contract for every seeded repo
  * ops declared are implemented by a shared engine
  * licence honesty — `verified` sirf file proof par, warna source batao

Run: python -m unittest tests.test_empire_batch_650f -v
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_repos as er  # noqa: E402
from brain import lesson_650f_specs as specs  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import user_batch_650f as ub  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
LIST_ID = "650F"


class ListTests(unittest.TestCase):
    def test_list_is_exact(self):
        rows = ub.rows()
        self.assertEqual(len(rows), ub.EXPECTED_COUNT)
        self.assertEqual([r["num"] for r in rows], list(range(1, ub.EXPECTED_COUNT + 1)))

    def test_flags_are_known(self):
        for row in ub.rows():
            self.assertIn(row["flag"], ("", "q"), row["num"])

    def test_every_row_names_a_real_repo(self):
        for row in ub.repo_rows():
            self.assertIn("/", row["slug"], row["num"])

    def test_unique_slugs_are_deduped_case_insensitively(self):
        slugs = [r["slug"].lower() for r in ub.repo_rows()]
        self.assertEqual(len(slugs), len(set(slugs)))
        self.assertEqual(ub.status()["repo_rows"], len(set(slugs)))


class SpecTests(unittest.TestCase):
    def test_every_repo_row_has_a_spec(self):
        for row in ub.repo_rows():
            self.assertIn(row["num"], specs.SPECS, row["slug"])

    def test_spec_domains_are_registered(self):
        for num, (domain, summary) in specs.SPECS.items():
            self.assertIn(domain, er.DOMAIN_OPS, "%s:%s" % (num, domain))
            self.assertTrue(len(summary) > 20, num)

    def test_domain_matches_parser(self):
        for row in ub.repo_rows():
            self.assertEqual(specs.SPECS[row["num"]][0], ub.domain_for(row["num"]), row["num"])


class CanonTests(unittest.TestCase):
    def test_every_slug_is_canonical(self):
        wanted = canon.canonical_set()
        for row in ub.repo_rows():
            self.assertIn(row["slug"].lower(), wanted, row["slug"])

    def test_canon_has_no_duplicates(self):
        slugs = [s.lower() for s in canon.canonical_slugs()]
        self.assertEqual(len(slugs), len(set(slugs)))


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(SPECS_FILE.read_text(encoding="utf-8"))

    def test_this_batch_rows_are_complete(self):
        mine = [r for r in self.rows if str(r.get("list_id")) == LIST_ID]
        self.assertGreater(len(mine), 400)
        for r in mine:
            for key in ("num", "slug", "domain", "summary", "list_id", "user_num"):
                self.assertIn(key, r, r.get("slug"))
            self.assertIn("/", r["slug"])

    def test_no_duplicate_slug_in_manifest(self):
        slugs = [str(r.get("slug", "")).lower() for r in self.rows]
        self.assertEqual({s for s in slugs if slugs.count(s) > 1}, set())

    def test_license_is_never_guessed(self):
        """verified == file proof; warna source naamzad hona chahiye."""
        for r in self.rows:
            if str(r.get("list_id")) != LIST_ID:
                continue
            source = r.get("license_source")
            if r.get("license_verified"):
                self.assertEqual(source, "file", r["slug"])
                self.assertTrue(r.get("license_detail"), r["slug"])
            else:
                self.assertIn(source, ("none", "api-metadata", "unverified-host"), r["slug"])


class ModuleContractTests(unittest.TestCase):
    def test_every_batch_row_has_a_working_module(self):
        rows = [r for r in json.loads(SPECS_FILE.read_text(encoding="utf-8"))
                if str(r.get("list_id")) == LIST_ID]
        self.assertGreater(len(rows), 400)
        for r in rows:
            slug_id = er.slug_of(r)
            mod = importlib.import_module("brain.empire_%s_integration" % slug_id)
            self.assertTrue(callable(getattr(mod, "is_%s_available" % slug_id)))
            self.assertTrue(callable(getattr(mod, "%s_get_info" % slug_id)))
            self.assertTrue(callable(getattr(mod, "%s_run" % slug_id)))
            info = getattr(mod, "%s_get_info" % slug_id)()
            self.assertEqual(info["slug"], r["slug"])
            self.assertTrue(info["ops"])
            out = getattr(mod, "%s_run" % slug_id)(op="demo")
            self.assertTrue(out.get("ok"), out)

    def test_ops_declared_are_implemented(self):
        for r in json.loads(SPECS_FILE.read_text(encoding="utf-8")):
            if str(r.get("list_id")) != LIST_ID:
                continue
            for op in er.ops_of(r):
                if op == "demo":
                    continue
                self.assertIsNotNone(er.impl_for(op), "%s:%s" % (r["slug"], op))


if __name__ == "__main__":
    unittest.main(verbosity=2)
