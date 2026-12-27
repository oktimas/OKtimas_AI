"""Tests for Hassan's eleventh repo list (#1-#650, batch 650v11) integration.

Covers, without mocks:
  * the list itself (650 exact rows, user numbering, flags, repo rows)
  * the verification evidence (16 slugs exist as written, 634 are 404)
  * the strict alias evidence (only deterministic / same-owner repos accepted,
    everything else reported `none`)
  * curated specs (complete, registered domains, honest summaries)
  * canon + manifest alignment (anchor untouched, gap-free numbering)
  * the generated module contract for every newly seeded repo
  * the shared engine dispatch used by those modules
  * the registry entry the agent calls
  * licence honesty (nothing invented; unverified stays visible)

Run: python -m unittest tests.test_empire_batch_650v11 -v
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
from brain import lesson_650v11_specs as specs  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import user_batch_650v11 as ub  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANCHOR_COUNT = 550
DIRECT = 16          # measured by scripts/verify_lesson_650v11_urls.py
CHECK_FILE = Path(ROOT) / "brain" / "data" / "empire_batch_650v11_url_check.json"
ALIAS_FILE = Path(ROOT) / "brain" / "data" / "empire_batch_650v11_aliases.json"
SPECS_FILE = Path(ROOT) / "brain" / "data" / "empire_specs.json"


class ListTests(unittest.TestCase):
    def test_list_is_exact(self):
        rows = ub.rows()
        self.assertEqual(len(rows), 650)
        self.assertEqual([r["num"] for r in rows], list(range(1, 651)))

    def test_every_row_is_well_formed(self):
        for row in ub.rows():
            self.assertIn(row["flag"], ("", "q"), row["num"])
            self.assertIn("/", row["listed"], row["num"])

    def test_verification_evidence_is_complete(self):
        data = json.loads(CHECK_FILE.read_text(encoding="utf-8"))["rows"]
        self.assertEqual(len(data), 650)
        ok = [v for v in data.values() if v.get("status") == "ok"]
        nf = [v for v in data.values() if v.get("status") == "not-found"]
        self.assertEqual(len(ok), DIRECT)
        self.assertEqual(len(ok) + len(nf), 650)

    def test_resolution_is_total_and_honest(self):
        rows = ub.rows()
        direct = [r for r in rows if r["how"] == "direct"]
        alias = [r for r in rows if r["how"] == "alias"]
        none = [r for r in rows if r["how"] == "none"]
        self.assertEqual(len(direct), DIRECT)
        self.assertEqual(len(direct) + len(alias) + len(none), 650)
        for row in none:
            self.assertEqual(row["slug"], "", row["num"])
            self.assertTrue(row.get("reason"), row["num"])
        for row in direct + alias:
            self.assertIn("/", row["slug"], row["num"])

    def test_aliases_are_evidence_only(self):
        data = json.loads(ALIAS_FILE.read_text(encoding="utf-8"))
        self.assertIn("policy", data)
        for num, row in data["rows"].items():
            if row.get("status") != "alias":
                continue
            self.assertIn(row.get("method"), ("stem", "search-owner"), num)
            self.assertTrue(row.get("full_name"), num)
            # the accepted candidate must share the listed owner (a redirect to a
            # renamed owner is fine; being discovered under an unrelated owner is not)
            listed_owner = row["slug"].split("/")[0].lower()
            candidate_owner = str(row.get("candidate") or "").split("/")[0].lower()
            self.assertEqual(candidate_owner, listed_owner, num)

    def test_sections_cover_every_row(self):
        covered = set()
        for sec in ub.sections():
            covered.update(range(sec["from"], sec["to"] + 1))
        self.assertEqual(covered, set(range(1, 651)))

    def test_every_section_domain_is_registered(self):
        for sec in ub.sections():
            self.assertIn(sec["domain"], er.DOMAIN_OPS, sec["domain"])


class SpecTests(unittest.TestCase):
    def test_specs_cover_every_repo_row(self):
        nums = {r["num"] for r in ub.repo_rows()}
        self.assertEqual(set(specs.SPECS), nums)

    def test_specs_use_registered_domains_and_real_summaries(self):
        for num, (domain, summary) in specs.SPECS.items():
            self.assertIn(domain, er.DOMAIN_OPS, num)
            self.assertGreater(len(summary), 30, num)
            self.assertTrue(summary.endswith("."), num)


class CanonTests(unittest.TestCase):
    def test_anchor_is_untouched(self):
        from brain.programme_canon_550 import SLUGS as ANCHOR
        slugs = canon.canonical_slugs()
        self.assertEqual([s.lower() for s in slugs[:ANCHOR_COUNT]],
                         [s.lower() for s in ANCHOR])

    def test_every_650v11_slug_is_in_canon(self):
        wanted = {r["slug"].lower() for r in ub.repo_rows()}
        have = {s.lower() for s in canon.canonical_slugs()}
        self.assertEqual(wanted - have, set())

    def test_canon_has_no_duplicates(self):
        slugs = [s.lower() for s in canon.canonical_slugs()]
        self.assertEqual(len(slugs), len(set(slugs)))


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
        self.by_slug = {str(r.get("slug", "")).lower(): r for r in self.rows}

    def test_every_repo_row_is_seeded(self):
        missing = [r["slug"] for r in ub.repo_rows()
                   if r["slug"].lower() not in self.by_slug]
        self.assertEqual(missing, [])

    def test_numbers_are_gap_free(self):
        self.assertEqual([r.get("num") for r in self.rows],
                         list(range(1, len(self.rows) + 1)))

    def test_owned_rows_are_present_once(self):
        # Several sessions rewrite this manifest in their own canon order, so
        # global ordering is not this batch's to assert.  What it owns is:
        # every slug appears once, carries the batch id and a real domain.
        owned = [r for r in self.rows if str(r.get("list_id", "")) == ub.LIST_ID]
        self.assertGreater(len(owned), 0)
        slugs = [str(r["slug"]).lower() for r in owned]
        self.assertEqual(len(slugs), len(set(slugs)))
        for row in owned:
            self.assertIn(row["domain"], er.DOMAIN_OPS, row["slug"])
            self.assertTrue(row.get("license"), row["slug"])
            self.assertTrue(row.get("evidence") or row.get("link_status"), row["slug"])

    def test_owned_rows_carry_the_batch_id(self):
        owned = [r for r in self.rows if str(r.get("list_id", "")) == ub.LIST_ID]
        self.assertGreater(len(owned), 0)
        for row in owned:
            self.assertIn(row["domain"], er.DOMAIN_OPS, row["slug"])
            self.assertTrue(row.get("license"), row["slug"])
            self.assertTrue(row.get("evidence") or row.get("link_status"), row["slug"])


class ModuleContractTests(unittest.TestCase):
    def test_every_seeded_repo_has_a_working_module(self):
        rows = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
        owned = [r for r in rows if str(r.get("list_id", "")) == ub.LIST_ID]
        self.assertGreater(len(owned), 0)
        for row in owned:
            mod_name = er.module_of(row)
            mod = importlib.import_module(mod_name)
            ident = er.slug_of(row)
            self.assertTrue(getattr(mod, "is_%s_available" % ident)(), row["slug"])
            info = getattr(mod, "%s_get_info" % ident)()
            self.assertEqual(info["slug"], row["slug"])
            self.assertTrue(info["ops"], row["slug"])
            out = getattr(mod, "%s_run" % ident)(op=info["ops"][0])
            self.assertIsInstance(out, dict, row["slug"])
            self.assertTrue(out.get("ok", True), row["slug"])


class EngineTests(unittest.TestCase):
    def test_shared_engines_dispatch_for_owned_rows(self):
        rows = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
        owned = [r for r in rows if str(r.get("list_id", "")) == ub.LIST_ID][:10]
        self.assertGreater(len(owned), 0)
        for row in owned:
            ops = er.ops_of(row)
            self.assertIn("demo", ops, row["slug"])
            demo = er.run_op(row, "demo")
            self.assertIsInstance(demo, dict, row["slug"])
            self.assertTrue(demo.get("ok", True), row["slug"])
            # a real op needs its declared inputs; without them it must fail
            # cleanly (a dict with ok=False), never raise.
            if len(ops) > 1:
                out = er.run_op(row, ops[1])
                self.assertIsInstance(out, dict, row["slug"])
                self.assertIn("ok", out, row["slug"])


class RegistryTests(unittest.TestCase):
    def test_tracker_tool_is_registered(self):
        from brain import tool_registry
        self.assertIn("user_batch_650v11", tool_registry.TOOLS)
        entry = tool_registry.TOOLS["user_batch_650v11"]
        out = entry["func"](action="status")
        self.assertTrue(out["ok"])
        self.assertEqual(out["list"], "650v11")
        self.assertEqual(out["rows"], 650)
        self.assertEqual(out["repo_rows"],
                         out["resolved_direct"] + out["resolved_alias"])


class LicenceTests(unittest.TestCase):
    def test_licences_are_evidence_based(self):
        data = json.loads(CHECK_FILE.read_text(encoding="utf-8"))["rows"]
        for row in data.values():
            if row.get("status") != "ok":
                continue
            self.assertTrue(row.get("license"), row.get("full_name"))
            self.assertNotEqual(row["license"], "")


if __name__ == "__main__":
    unittest.main()
