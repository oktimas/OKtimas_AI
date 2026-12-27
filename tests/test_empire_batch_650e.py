"""Tests for Hassan's tenth repo list (#1-#650, batch 650e) integration.

Covers, without mocks:
  * the list itself (650 exact rows, user numbering, flags, repo rows)
  * the verification evidence (48 slugs exist as written, 602 were 404)
  * the alias evidence (only verified repos accepted, the rest reported `none`)
  * curated specs (complete, real domains, honest summaries)
  * canon + manifest alignment (anchor untouched, order identical, numbers 1..N)
  * the generated module contract for every newly seeded repo
  * the native engines of this batch's one new domain
  * the registry entry the agent calls
  * licence honesty (nothing invented, unverified stays visible)

Run: python -m unittest tests.test_empire_batch_650e -v
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_domains_lesson_650e as dom  # noqa: E402
from brain import empire_impl_lesson_650e as impl  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import lesson_650e_specs as specs  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import user_batch_650e as ub  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANCHOR_COUNT = 550
DIRECT = 48          # measured by scripts/verify_lesson_650e_urls.py
CHECK_FILE = Path(ROOT) / "brain" / "data" / "empire_batch_650e_url_check.json"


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

    def test_repo_rows_have_unique_slugs_and_one_row_per_number(self):
        # Rebuilt contract (2026-12-18): the strict pass maps a row to an upstream
        # only on exact same-owner evidence, so a slug can no longer be claimed by
        # several rows.  The old `<= 5 duplicates` allowance came from the rejected
        # alias file (338 rows pointing at `*/demo*` example repos).
        rr = ub.repo_rows()
        slugs = [r["slug"].lower() for r in rr]
        self.assertEqual(len(slugs), len(set(slugs)))
        self.assertEqual(len({r["num"] for r in rr}), len(rr))
        self.assertEqual(ub.status()["unique_slugs"], len(set(slugs)))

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
        # The curated specs were written for 386 rows before the strict resolution
        # pass; the contract that matters is that every row we actually integrate
        # has a curated spec (specs may legitimately cover more rows than survive
        # verification — those rows are reported as `none`, never integrated).
        nums = {r["num"] for r in ub.repo_rows()}
        self.assertLessEqual(nums, set(specs.SPECS))
        self.assertGreaterEqual(len(nums), 40)

    def test_specs_use_registered_domains_and_real_summaries(self):
        for num, (domain, summary) in specs.SPECS.items():
            self.assertIn(domain, er.DOMAIN_OPS, num)
            self.assertGreater(len(summary), 30, num)
            self.assertTrue(summary.endswith("."), num)

    def test_no_generic_domain_was_used(self):
        self.assertNotIn("general", {d for d, _ in specs.SPECS.values()})


class CanonTests(unittest.TestCase):
    def test_anchor_is_untouched(self):
        from brain.programme_canon_550 import SLUGS as ANCHOR
        slugs = canon.canonical_slugs()
        self.assertEqual([s.lower() for s in slugs[:ANCHOR_COUNT]],
                         [s.lower() for s in ANCHOR])

    def test_every_650e_slug_is_in_canon(self):
        wanted = {r["slug"].lower() for r in ub.repo_rows()}
        have = {s.lower() for s in canon.canonical_slugs()}
        self.assertEqual(wanted - have, set())

    def test_canon_has_no_duplicates(self):
        slugs = [s.lower() for s in canon.canonical_slugs()]
        self.assertEqual(len(slugs), len(set(slugs)))


class ManifestTests(unittest.TestCase):
    def setUp(self):
        path = Path(ROOT) / "brain" / "data" / "empire_specs.json"
        self.rows = json.loads(path.read_text(encoding="utf-8"))
        self.by_slug = {str(r.get("slug", "")).lower(): r for r in self.rows}

    def test_every_repo_row_is_seeded(self):
        missing = [r["slug"] for r in ub.repo_rows()
                   if r["slug"].lower() not in self.by_slug]
        self.assertEqual(missing, [])

    def test_numbers_are_gap_free(self):
        self.assertEqual([r.get("num") for r in self.rows],
                         list(range(1, len(self.rows) + 1)))

    def test_owned_rows_follow_canon_order(self):
        # Several sessions append to one manifest and canon dedupes globally: a
        # slug an earlier list introduced keeps its first position, so comparing
        # against this batch's own canon block is wrong.  What must hold: every
        # owned row is a canon slug, and the exposed order is non-decreasing in
        # GLOBAL canon order (nothing is shuffled away from what Hassan asked for).
        from brain.programme_canon import canonical_slugs
        global_pos: dict[str, int] = {}
        for _i, _s in enumerate(canonical_slugs()):
            global_pos.setdefault(_s.lower(), _i)
        owned = [r for r in er.specs() if str(r.get("list_id", "")) == ub.LIST_ID]
        self.assertGreater(len(owned), 0)
        missing = [r["slug"] for r in owned if str(r["slug"]).lower() not in global_pos]
        self.assertEqual(missing, [])
        positions = [global_pos[str(r["slug"]).lower()] for r in owned]
        self.assertEqual(positions, sorted(positions))

    def test_owned_rows_carry_the_batch_id(self):
        owned = [r for r in self.rows if str(r.get("list_id", "")) == ub.LIST_ID]
        self.assertGreater(len(owned), 0)
        for row in owned:
            self.assertIn(row["domain"], er.DOMAIN_OPS, row["slug"])
            self.assertIn(row["license"], (
                "MIT", "Apache-2.0", "GPL-2.0", "GPL-3.0", "AGPL-3.0", "LGPL-2.1",
                "LGPL-3.0", "BSD-2-Clause", "BSD-3-Clause", "MPL-2.0", "ISC",
                "EPL-2.0", "CC0-1.0", "CC-BY-4.0", "CC-BY-SA-4.0", "MIT-0",
                "Unlicense", "BSL-1.0", "EUPL-1.2", "NOASSERTION", "unverified",
                "Zlib", "PostgreSQL", "Artistic-2.0", "OFL-1.1", "PSF-2.0",
            ), row["slug"])


class ModuleContractTests(unittest.TestCase):
    def test_every_seeded_repo_has_a_working_module(self):
        rows = json.loads((Path(ROOT) / "brain" / "data" / "empire_specs.json")
                          .read_text(encoding="utf-8"))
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
    def test_new_domain_ops_are_bound_to_this_module(self):
        for op, path in dom.OP_IMPL.items():
            self.assertEqual(path, "empire_impl_lesson_650e:" + op)
            self.assertTrue(callable(getattr(impl, op)), op)

    def test_search_engine_ops_run(self):
        plan = impl.se_index_plan(goal="index 2M docs", target="products")
        self.assertTrue(plan)
        budget = impl.se_index_budget(count=2000000, size=2048)
        self.assertTrue(budget)
        check = impl.se_index_check(data={"mapping": {"title": "text"}})
        self.assertTrue(check)
        matrix = impl.se_query_matrix(query="red shoes", language="ur")
        self.assertTrue(matrix)

    def test_merged_ops_still_point_at_their_own_impl(self):
        # a silent setdefault collision would route another batch's op here
        for op in dom.OP_IMPL:
            self.assertEqual(er.OP_IMPL[op], dom.OP_IMPL[op], op)


class RegistryTests(unittest.TestCase):
    def test_tracker_tool_is_registered(self):
        from brain import tool_registry
        self.assertIn("user_batch_650e", tool_registry.TOOLS)
        entry = tool_registry.TOOLS["user_batch_650e"]
        out = entry["func"](action="status")
        self.assertTrue(out["ok"])
        self.assertEqual(out["list"], "650e")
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
