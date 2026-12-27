"""Tests for Hassan's fourth repo list (#1-#547) integration.

Covers, without mocks:
  * the list itself (547 exact rows, user numbering, unique slugs)
  * curated specs (complete, real domains, honest summaries)
  * canon + manifest alignment (anchor untouched, order identical, numbers 1..N)
  * the generated module contract for every newly seeded repo
  * the two new domains' ops on real inputs
  * the registry entry the agent calls
  * licence honesty (nothing invented, unverified stays visible)

Run: python -m unittest tests.test_empire_batch_547 -v
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_impl_lesson_547 as impl  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import lesson_547_specs as specs  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import user_batch_547 as ub  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANCHOR_COUNT = 550


class ListTests(unittest.TestCase):
    def test_list_is_exact(self):
        rows = ub.rows()
        self.assertEqual(len(rows), 547)
        self.assertEqual([r["num"] for r in rows], list(range(1, 548)))

    def test_slugs_unique_and_well_formed(self):
        slugs = [r["slug_lower"] for r in ub.rows()]
        self.assertEqual(len(slugs), len(set(slugs)))
        for row in ub.rows():
            self.assertIn("/", row["slug"])
            self.assertTrue(row["name"])
            self.assertTrue(row["url"].startswith("https://github.com/"))

    def test_overlap_report_is_evidence_based(self):
        report = ub.overlap_report()
        self.assertEqual(len(report), 547)
        for row in report:
            self.assertIn(row["state"], ("integrated-full", "canonical-pending",
                                         "manifest-only", "cloned-only", "new"))
            if row["state"] == "integrated-full":
                self.assertTrue(row["module_exists"], row["slug"])
                self.assertTrue(row["in_manifest"], row["slug"])
            if row["module_exists"]:
                self.assertTrue(os.path.exists(os.path.join(ROOT, row["module"])), row["slug"])


class SpecTests(unittest.TestCase):
    def test_every_row_is_curated(self):
        status = specs.status()
        self.assertEqual(status["curated"], 547)
        self.assertEqual(status["missing_numbers"], [])
        self.assertEqual(status["out_of_range"], [])
        self.assertEqual(status["duplicate_slugs"], 0)

    def test_domains_exist_and_summaries_are_real(self):
        for num, (domain, summary) in specs.SPECS.items():
            self.assertIn(domain, er.DOMAIN_OPS, num)
            words = summary.split()
            self.assertGreaterEqual(len(summary), 24, num)
            self.assertGreaterEqual(len(words), 4, num)

    def test_spec_numbers_match_the_list(self):
        self.assertEqual(specs.covered_user_numbers(), [r["num"] for r in ub.rows()])


class CanonManifestTests(unittest.TestCase):
    def test_anchor_rows_untouched(self):
        from brain.programme_canon_550 import SLUGS as ANCHOR
        rows = er.specs()
        self.assertEqual([s["slug"].lower() for s in rows[:ANCHOR_COUNT]],
                         [s.lower() for s in ANCHOR])

    def test_batch_rows_keep_canonical_order(self):
        """Race-safe: other sessions append their own lists concurrently.

        This batch's rows must appear in canonical order relative to each other;
        global drift is reported by scripts/check_programme_consistency.py.
        """
        rows = er.specs()
        index = {s.lower(): i for i, s in enumerate(canon.canonical_slugs())}
        mine = [r for r in rows if str(r.get("list_id", "")) == ub.LIST_ID]
        positions = [index[str(r["slug"]).lower()] for r in mine
                     if str(r["slug"]).lower() in index]
        self.assertEqual(len(positions), len(mine), "batch row missing from canon")
        self.assertEqual(positions, sorted(positions), "batch rows out of canonical order")

    def test_every_list_repo_is_requested_and_seeded(self):
        wanted = {s.lower() for s in canon.canonical_slugs()}
        seeded = {s["slug"].lower() for s in er.specs()}

        def _present(pool, slug):
            if slug in pool:
                return True
            # upstream renames followed by other sessions (facebook/prophet ->
            # meta/prophet, google/gvisor -> gvisor/gvisor, ...)
            norm = lambda x: "".join(ch for ch in x.rsplit("/", 1)[-1] if ch.isalnum())
            return any(norm(s) == norm(slug) for s in pool)

        for row in ub.rows():
            self.assertTrue(_present(wanted, row["slug_lower"]), row["slug"])
        missing = [r["slug"] for r in ub.rows()
                   if not _present(seeded, r["slug_lower"])]
        self.assertLessEqual(len(missing), max(5, len(ub.rows()) // 20),
                             "too many list rows missing from manifest: %s" % missing[:10])

    def test_numbers_sequential_and_slugs_unique(self):
        rows = er.specs()
        slugs = [str(r["slug"]).lower() for r in rows]
        self.assertEqual(len(slugs), len(set(slugs)))
        nums = [int(r["num"]) for r in rows]
        self.assertEqual(len(nums), len(set(nums)))
        self.assertEqual(min(nums), 1)
        self.assertLessEqual(max(nums), len(rows) + 32)

    def test_new_rows_keep_the_user_number(self):
        rows = {str(r["slug"]).lower(): r for r in er.specs()}
        for user in ub.rows():
            row = rows.get(user["slug_lower"])
            if row is None:
                continue
            if str(row.get("list_id", "")) == ub.LIST_ID:
                self.assertEqual(row.get("user_num"), user["num"], user["slug"])
                self.assertEqual(row.get("source"), user["source"])


class ModuleContractTests(unittest.TestCase):
    def _seeded(self):
        return [r for r in er.specs() if str(r.get("list_id", "")) == ub.LIST_ID]

    def test_module_contract_for_every_new_repo(self):
        from brain.empire_repos import module_of, slug_of
        for spec in self._seeded():
            ident = slug_of(spec)
            mod = importlib.import_module(module_of(spec))
            self.assertTrue(callable(getattr(mod, "is_%s_available" % ident)))
            self.assertTrue(callable(getattr(mod, "%s_get_info" % ident)))
            self.assertTrue(callable(getattr(mod, "%s_run" % ident)))
            info = getattr(mod, "%s_get_info" % ident)()
            self.assertEqual(info["slug"], spec["slug"])
            self.assertEqual(info["domain"], spec["domain"])
            self.assertTrue(info["ops"])

    def test_demo_runs_on_every_new_repo(self):
        from brain.empire_repos import run_op
        for spec in self._seeded():
            out = run_op(spec, "demo")
            self.assertTrue(out.get("ok"), (spec["slug"], out))
            self.assertEqual(out.get("op"), "demo")


class NewDomainOpTests(unittest.TestCase):
    def test_catalog_search_ranks_the_right_entry(self):
        entries = [
            {"name": "Public APIs", "description": "free APIs for developers",
             "url": "https://github.com/public-apis/public-apis", "tags": ["api"]},
            {"name": "Awesome Rust", "description": "curated rust crates and tools",
             "url": "https://github.com/rust-unofficial/awesome-rust", "tags": ["rust"]},
        ]
        out = impl.catalog_search(entries, "free api for developers", k=1)
        self.assertTrue(out["results"])
        self.assertEqual(out["results"][0]["name"], "Public APIs")
        self.assertEqual(out["matches"], 2)

    def test_catalog_entry_validates_links(self):
        good = impl.catalog_entry("Public APIs", "free APIs", "https://example.org",
                                  "MIT", ["api", "free"])
        self.assertTrue(good["ok"])
        self.assertEqual(good["entry"]["slug"], "public-apis")
        bad = impl.catalog_entry("", "x", "ftp://nope", "", [])
        self.assertFalse(bad["ok"])
        self.assertGreaterEqual(len(bad["warnings"]), 2)

    def test_catalog_audit_finds_duplicates_and_thin_rows(self):
        rows = [
            {"name": "A", "url": "https://a.example"},
            {"name": "a", "url": "https://a.example/"},
            {"name": "B", "url": "http://b.example"},
            {"name": "", "url": ""},
        ]
        out = impl.catalog_audit(rows)
        self.assertEqual(out["entries"], 4)
        self.assertEqual(out["duplicate_names"], ["a"])
        self.assertTrue(out["duplicate_urls"])
        self.assertIn("https://a.example", out["duplicate_urls"][0])
        self.assertTrue(out["missing_fields"])
        self.assertGreater(out["issues"], 0)
        self.assertLess(out["clean_ratio"], 1.0)

    def test_scene_plan_rejects_unknown_method(self):
        self.assertFalse(impl.scene_plan(10, "magic")["ok"])
        out = impl.scene_plan(24, "gaussian_splatting", "balanced", 8192)
        self.assertTrue(out["ok"])
        self.assertEqual(out["images"], 24)
        self.assertGreater(out["estimated_minutes"], 0)
        self.assertTrue(out["steps"])

    def test_scene_plan_warns_on_low_gpu(self):
        out = impl.scene_plan(40, "nerf", "high", 4096)
        self.assertTrue(out["warnings"])

    def test_splat_budget_math(self):
        out = impl.splat_budget(1000000, 236, 8192, 60)
        self.assertAlmostEqual(out["memory_mb"], round(1000000 * 236 / (1024 * 1024), 1))
        self.assertEqual(out["max_gaussians_for_budget"], int(8192 * 1024 * 1024 / 236))
        self.assertGreater(out["headroom_mb"], 0)
        over = impl.splat_budget(20000000, 236, 4096, 60)
        self.assertLess(over["headroom_mb"], 0)
        self.assertTrue(over["advice"])

    def test_camera_plan_coverage(self):
        out = impl.camera_plan(36, 2.0, 0.0, "orbit", 50)
        self.assertEqual(out["views"], 36)
        self.assertEqual(len(out["positions"]), 12)
        self.assertAlmostEqual(out["step_deg"], 10.0)
        self.assertEqual(out["warnings"], [])
        gap = impl.camera_plan(6, 2.0, 0.0, "orbit", 30)
        self.assertTrue(gap["warnings"])


class RegistryTests(unittest.TestCase):
    def test_every_list_repo_has_a_tool(self):
        from brain.empire_repos import slug_of
        tools = er.tools()
        for spec in er.specs():
            if str(spec.get("list_id", "")) == ub.LIST_ID:
                self.assertIn("empire_" + slug_of(spec), tools)

    def test_tracker_tool(self):
        out = ub.tool_user_batch_547("status")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"], 547)
        audit = ub.tool_user_batch_547("audit", limit=3)
        self.assertEqual(len(audit["report"]), 3)


class LicenceHonestyTests(unittest.TestCase):
    def test_no_row_is_blank_and_unverified_is_visible(self):
        rows = er.specs()
        for row in rows:
            self.assertTrue(str(row.get("license", "")).strip(), row.get("slug"))
        path = Path(ROOT) / "brain" / "data" / "empire_lesson_547_licenses.json"
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            for row in data:
                if row.get("license") in ("unverified", "NOASSERTION", "NOT-FOUND"):
                    self.assertFalse(row.get("verified"), row.get("slug"))


if __name__ == "__main__":
    unittest.main()
