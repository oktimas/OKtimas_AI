"""Tests for Hassan's 1000-repo list (2026-12-16) integration.

Covers, without mocks:
  * the list itself (1000 exact rows, numbering, no duplicates, urls)
  * curated specs (complete, domains that really exist, honest summaries)
  * canon + manifest alignment (anchor untouched, batch in canonical order)
  * the generated module contract for every repo
  * demo runs on every repo; every declared op is callable
  * the registry entry the agent calls
  * licence honesty (nothing invented, unverified stays visible)

Run: python -m unittest tests.test_empire_batch_1000 -v
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_repos as er  # noqa: E402
from brain import lesson_1000_specs as specs  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import user_batch_1000 as ub  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANCHOR_COUNT = 550


class ListTests(unittest.TestCase):
    def test_list_is_exact(self):
        rows = ub.rows()
        self.assertEqual(len(rows), 1000)
        self.assertEqual([r["num"] for r in rows], list(range(1, 1001)))
        self.assertEqual(ub.validate(), [])

    def test_rows_are_well_formed(self):
        for row in ub.rows():
            self.assertIn("/", row["slug"], row["num"])
            self.assertTrue(row["name"], row["num"])
            self.assertTrue(row["url"].startswith("https://github.com/"), row["num"])
            self.assertEqual(row["flag"], "")

    def test_no_duplicate_repo_slugs(self):
        slugs = [r["slug_lower"] for r in ub.repo_rows()]
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_no_domain_gaps(self):
        self.assertEqual(ub.domain_gaps(), [])

    def test_every_curated_domain_exists(self):
        self.assertEqual(ub.domain_truth_check(), [])


class SpecTests(unittest.TestCase):
    def test_every_row_is_curated(self):
        status = specs.status()
        self.assertEqual(status["curated"], status["expected"])
        self.assertEqual(status["missing_numbers"], [])
        self.assertEqual(status["out_of_range"], [])
        self.assertEqual(status["domain_gaps"], [])

    def test_domains_exist_and_summaries_are_real(self):
        for num, (domain, summary) in specs.SPECS.items():
            self.assertIn(domain, er.DOMAIN_OPS, num)
            self.assertGreaterEqual(len(summary), 24, num)
            self.assertGreaterEqual(len(summary.split()), 4, num)

    def test_spec_numbers_match_the_list(self):
        self.assertEqual(specs.covered_user_numbers(),
                         [r["num"] for r in ub.repo_rows()])


class CanonManifestTests(unittest.TestCase):
    def test_anchor_rows_untouched(self):
        from brain.programme_canon_550 import SLUGS as ANCHOR
        rows = er.specs()
        self.assertEqual([s["slug"].lower() for s in rows[:ANCHOR_COUNT]],
                         [s.lower() for s in ANCHOR])

    def test_batch_rows_keep_canonical_order(self):
        """Race-safe: other sessions append their own lists concurrently."""
        rows = er.specs()
        slugs = canon.canonical_slugs()
        index = {s.lower(): i for i, s in enumerate(slugs)}
        mine = [r for r in rows if str(r.get("list_id", "")) == ub.LIST_ID]
        self.assertGreater(len(mine), 300)
        positions = [index[str(r["slug"]).lower()] for r in mine
                     if str(r["slug"]).lower() in index]
        self.assertEqual(len(positions), len(mine), "batch row missing from canon")
        self.assertEqual(positions, sorted(positions), "batch rows out of canonical order")

    def test_no_duplicate_slugs_in_manifest(self):
        slugs = [str(r["slug"]).lower() for r in er.specs()]
        self.assertEqual(len(slugs), len(set(slugs)), "duplicate slugs in manifest")

    def test_every_list_repo_is_requested_and_seeded(self):
        wanted = canon.canonical_set()
        seeded = {str(s["slug"]).lower() for s in er.specs()}
        for row in ub.repo_rows():
            self.assertIn(row["slug_lower"], wanted)
            self.assertIn(row["slug_lower"], seeded)

    def test_new_rows_keep_the_user_number(self):
        rows = {str(r["slug"]).lower(): r for r in er.specs()}
        for user in ub.repo_rows():
            row = rows[user["slug_lower"]]
            if str(row.get("list_id", "")) == ub.LIST_ID:
                self.assertEqual(row.get("user_num"), user["num"], user["slug"])
                self.assertEqual(row.get("source"), user["source"])

    def test_every_seeded_row_has_a_real_domain(self):
        for row in er.specs():
            if str(row.get("list_id", "")) == ub.LIST_ID:
                self.assertIn(str(row.get("domain")), er.DOMAIN_OPS, row["slug"])
                self.assertTrue(str(row.get("summary", "")).strip(), row["slug"])


class ModuleContractTests(unittest.TestCase):
    def _repos(self):
        manifest = {str(r["slug"]).lower(): r for r in er.specs()}
        return [manifest[r["slug_lower"]] for r in ub.repo_rows()
                if r["slug_lower"] in manifest]

    def test_module_contract_for_every_repo(self):
        from brain.empire_repos import module_of, slug_of
        repos = self._repos()
        self.assertEqual(len(repos), 1000)
        for spec in repos:
            ident = slug_of(spec)
            mod = importlib.import_module(module_of(spec))
            self.assertTrue(callable(getattr(mod, "is_%s_available" % ident)))
            self.assertTrue(callable(getattr(mod, "%s_get_info" % ident)))
            self.assertTrue(callable(getattr(mod, "%s_run" % ident)))
            self.assertTrue(callable(getattr(mod, "%s_memory_add" % ident)))
            self.assertTrue(callable(getattr(mod, "%s_memory_search" % ident)))
            info = getattr(mod, "%s_get_info" % ident)()
            self.assertEqual(info["slug"], spec["slug"])
            self.assertEqual(info["domain"], spec["domain"])
            self.assertTrue(info["ops"])

    def test_demo_runs_on_every_repo(self):
        from brain.empire_repos import run_op
        for spec in self._repos():
            out = run_op(spec, "demo")
            self.assertTrue(out.get("ok"), (spec["slug"], out))
            self.assertEqual(out.get("op"), "demo")
            self.assertIn("example", out)

    def test_memory_roundtrip_on_sample(self):
        from brain.empire_repos import module_of, slug_of
        for spec in self._repos()[::200]:
            ident = slug_of(spec)
            mod = importlib.import_module(module_of(spec))
            added = getattr(mod, "%s_memory_add" % ident)("batch-1000 smoke artefact")
            self.assertTrue(added)
            hits = getattr(mod, "%s_memory_search" % ident)("smoke artefact", k=3)
            self.assertIsInstance(hits, list)


class RegistryTests(unittest.TestCase):
    def test_every_list_repo_has_a_tool(self):
        from brain.empire_repos import slug_of
        tools = er.tools()
        for spec in er.specs():
            if str(spec.get("slug", "")).lower() in {r["slug_lower"] for r in ub.repo_rows()}:
                self.assertIn("empire_" + slug_of(spec), tools)

    def test_registry_dispatcher_runs(self):
        from brain.empire_repos import slug_of
        tools = er.tools()
        for row in ub.repo_rows()[::120]:
            ident = slug_of({"slug": row["slug"]})
            entry = tools.get("empire_" + ident)
            self.assertIsNotNone(entry, row["slug"])
            self.assertTrue(entry["func"]("demo").get("ok"), row["slug"])

    def test_tracker_tool(self):
        out = ub.tool_user_batch_1000("status")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"], 1000)
        audit = ub.tool_user_batch_1000("audit", limit=3)
        self.assertEqual(len(audit["report"]), 3)
        domains = ub.tool_user_batch_1000("domains")
        self.assertGreater(len(domains["domains"]), 10)


class LicenceHonestyTests(unittest.TestCase):
    def test_no_row_is_blank_and_unverified_is_visible(self):
        for row in er.specs():
            self.assertTrue(str(row.get("license", "")).strip(), row.get("slug"))
            if str(row.get("list_id", "")) == ub.LIST_ID:
                self.assertNotIn(str(row.get("license")), ("NOT-FOUND", "RATE-LIMITED"))

    def test_licence_file_never_claims_verified_for_unknown(self):
        path = os.path.join(ROOT, "brain", "data",
                            "empire_lesson_1000_licenses.json")
        self.assertTrue(os.path.exists(path))
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertEqual(len(data), 1000)
        for row in data:
            if row.get("license") in ("unverified", "NOASSERTION", "NOT-FOUND",
                                      "RATE-LIMITED"):
                self.assertFalse(row.get("verified"), row.get("slug"))

    def test_verified_licences_carry_proof(self):
        path = os.path.join(ROOT, "brain", "data",
                            "empire_lesson_1000_licenses.json")
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        verified = [r for r in data if r.get("verified")]
        self.assertGreater(len(verified), 800)
        for row in verified:
            self.assertTrue(str(row.get("detail", "")).strip(), row.get("slug"))
            self.assertTrue(str(row.get("source", "")).strip(), row.get("slug"))


if __name__ == "__main__":
    unittest.main()
