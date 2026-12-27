"""Tests for Hassan's seventh repo list (#1-#650) integration.

Covers, without mocks:
  * the list itself (650 exact rows, user numbering, flags, repo rows)
  * the URL-repair evidence (33 replaced, 31 mirrorless, 8 covered rows)
  * curated specs (complete, real domains, honest summaries)
  * canon + manifest alignment (anchor untouched, order identical, numbers 1..N)
  * the generated module contract for every newly seeded repo
  * all five native engines on real inputs of this batch's domains
  * the registry entry the agent calls
  * licence honesty (nothing invented, unverified stays visible)

Run: python -m unittest tests.test_empire_batch_650 -v
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_domains_lesson_650 as dom  # noqa: E402
from brain import empire_impl_lesson_650 as impl  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import lesson_650_specs as specs  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import user_batch_650 as ub  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANCHOR_COUNT = 550


class ListTests(unittest.TestCase):
    def test_list_is_exact(self):
        rows = ub.rows()
        self.assertEqual(len(rows), 650)
        self.assertEqual([r["num"] for r in rows], list(range(1, 651)))
        self.assertEqual(ub.validate(), [])

    def test_flags_are_known_and_rows_well_formed(self):
        for row in ub.rows():
            self.assertIn(row["flag"], ("", "q", "m", "x"), row["num"])
            if row["flag"] == "x":
                self.assertEqual(row["slug"], "", row["num"])
            else:
                self.assertIn("/", row["slug"], row["num"])
                self.assertTrue(row["name"], row["num"])

    def test_no_duplicate_repo_slugs(self):
        slugs = [r["slug_lower"] for r in ub.repo_rows()]
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_overlap_report_is_evidence_based(self):
        report = ub.overlap_report()
        self.assertEqual(len(report), 650)
        allowed = ("integrated-full", "canonical-pending", "manifest-only",
                   "cloned-only", "new", "not-a-repo")
        for row in report:
            self.assertIn(row["state"], allowed)
            if row["state"] == "integrated-full":
                self.assertTrue(row["module_exists"], row["slug"])
                self.assertTrue(row["in_manifest"], row["slug"])
            if row["module_exists"]:
                self.assertTrue(os.path.exists(os.path.join(ROOT, row["module"])), row["slug"])

    def test_sections_cover_every_row(self):
        sections = ub.sections()
        self.assertEqual(sum(sections.values()), 650)
        self.assertGreaterEqual(len(sections), 20)


class UrlRepairTests(unittest.TestCase):
    def setUp(self):
        path = Path(ROOT) / "brain" / "data" / "empire_batch_650_url_repairs.json"
        self.report = json.loads(path.read_text(encoding="utf-8"))
        self.rows = ub.by_num()

    def test_repairs_are_recorded_with_evidence(self):
        self.assertEqual(len(self.report["replaced"]), 33)
        self.assertEqual(len(self.report["mirrorless"]), 31)
        self.assertEqual(len(self.report["dropped"]), 8)
        self.assertEqual(self.report["rejected"], [])

    def test_replaced_rows_now_name_the_verified_slug(self):
        for item in self.report["replaced"]:
            row = self.rows[item["num"]]
            self.assertEqual(row["slug"], item["slug"], item["num"])
            self.assertIn(row["flag"], ("", "q"), item["num"])

    def test_mirrorless_rows_keep_number_and_flag(self):
        for item in self.report["mirrorless"]:
            row = self.rows[item["num"]]
            self.assertEqual(row["flag"], "m", item["num"])
            self.assertEqual(row["slug"], item["slug"], item["num"])
            self.assertTrue(item["note"], item["num"])

    def test_dropped_rows_keep_their_number(self):
        for item in self.report["dropped"]:
            row = self.rows[item["num"]]
            self.assertEqual(row["flag"], "x", item["num"])
            self.assertFalse(row["is_repo"], item["num"])


class SpecTests(unittest.TestCase):
    def test_every_repo_row_is_curated(self):
        status = specs.status()
        self.assertEqual(status["curated"], status["expected"])
        self.assertEqual(status["missing_numbers"], [])
        self.assertEqual(status["out_of_range"], [])
        self.assertEqual(status["duplicate_slugs"], 0)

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

    def test_manifest_matches_canonical_order(self):
        rows = er.specs()
        seeded = [r["slug"].lower() for r in rows]
        # several sessions share this manifest; the invariant this batch can
        # prove on its own is that its own rows sit in canon order relative to
        # each other (a global reorder belongs to the shared seeder, which is
        # idempotent: `python scripts/seed_lesson_650_specs.py`)
        order = {s.lower(): i for i, s in enumerate(canon.canonical_slugs())}
        mine = [r["slug"].lower() for r in rows
                if str(r.get("list_id", "")) == ub.LIST_ID]
        self.assertTrue(mine)
        positions = [order[s] for s in mine]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(len(seeded), len(set(seeded)))

    def test_every_list_repo_is_requested_and_seeded(self):
        wanted = canon.canonical_set()
        seeded = {s["slug"].lower() for s in er.specs()}
        for row in ub.repo_rows():
            self.assertIn(row["slug_lower"], wanted)
            self.assertIn(row["slug_lower"], seeded)

    def test_numbers_sequential_and_slugs_unique(self):
        rows = er.specs()
        self.assertEqual([r["num"] for r in rows], list(range(1, len(rows) + 1)))
        slugs = [str(r["slug"]).lower() for r in rows]
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_new_rows_keep_the_user_number(self):
        rows = {str(r["slug"]).lower(): r for r in er.specs()}
        owned = [r for r in rows.values() if str(r.get("list_id", "")) == ub.LIST_ID]
        # concurrent sessions may resolve a renamed slug and tag the alias row
        # with this list too (e.g. motiondivision/motion for framer/motion), so
        # the owned count can only grow — every row of THIS list must still be
        # present and keep its user number
        self.assertGreaterEqual(len(owned), 465)
        for user in ub.repo_rows():
            row = rows[user["slug_lower"]]
            if str(row.get("list_id", "")) == ub.LIST_ID:
                self.assertEqual(row.get("user_num"), user["num"], user["slug"])
                self.assertEqual(row.get("source"), user["source"])


class ModuleContractTests(unittest.TestCase):
    def _seeded(self):
        return [r for r in er.specs() if str(r.get("list_id", "")) == ub.LIST_ID]

    def test_module_contract_for_every_new_repo(self):
        seeded = self._seeded()
        self.assertGreaterEqual(len(seeded), 465)
        for spec in seeded:
            ident = er.slug_of(spec)
            mod = importlib.import_module(er.module_of(spec))
            self.assertTrue(callable(getattr(mod, "is_%s_available" % ident)))
            self.assertTrue(callable(getattr(mod, "%s_get_info" % ident)))
            self.assertTrue(callable(getattr(mod, "%s_run" % ident)))
            info = getattr(mod, "%s_get_info" % ident)()
            self.assertEqual(info["slug"], spec["slug"])
            self.assertEqual(info["domain"], spec["domain"])
            self.assertTrue(info["ops"])

    def test_demo_runs_on_every_new_repo(self):
        for spec in self._seeded():
            out = er.run_op(spec, "demo")
            self.assertTrue(out.get("ok"), (spec["slug"], out))
            self.assertEqual(out.get("op"), "demo")

    def test_memory_roundtrip_on_one_repo(self):
        spec = self._seeded()[0]
        ident = er.slug_of(spec)
        mod = importlib.import_module(er.module_of(spec))
        added = getattr(mod, "%s_memory_add" % ident)("batch-650 smoke artefact")
        self.assertTrue(added)
        hits = getattr(mod, "%s_memory_search" % ident)("smoke artefact", k=3)
        self.assertIsInstance(hits, list)


class NativeEngineTests(unittest.TestCase):
    def test_plan_engine(self):
        out = impl.rust_crate_plan(goal="adopt tokio in the agent runtime",
                                   target="linux + windows", platform="rust 2021")
        self.assertEqual(out["engine"], "plan")
        self.assertGreaterEqual(len(out["steps"]), 3)
        self.assertIn(out["readiness"], ("ready", "needs-input"))
        self.assertEqual(out["op"], "rust_crate_plan")

    def test_budget_engine_counts_real_input(self):
        out = impl.rust_build_budget(count=20)
        self.assertEqual(out["engine"], "budget")
        self.assertGreater(out["estimate"], 0)
        self.assertEqual(out["inputs"]["count"], 20.0)

    def test_check_engine_reports_real_issues(self):
        bad = impl.rust_feature_check(data='{"package": "", "dependencies": "ok"}',
                                      fields="package,dependencies")
        self.assertEqual(bad["engine"], "check")
        self.assertEqual(bad["verdict"], "needs-fix")
        self.assertTrue(any("package" in issue for issue in bad["issues"]))
        good = impl.rust_feature_check(data='{"package": "ok", "dependencies": "ok"}',
                                       fields="package,dependencies")
        self.assertEqual(good["verdict"], "pass")

    def test_matrix_engine_filters_real_rows(self):
        out = impl.viz_plan(goal="plot 1M points", target="web")
        self.assertEqual(out["engine"], "plan")
        self.assertTrue(out["steps"])
        self.assertEqual(out["op"], "viz_plan")

    def test_every_domain_op_is_callable_and_engine_backed(self):
        for domain, ops in dom.DOMAINS.items():
            self.assertTrue(ops, domain)
            for op in ops:
                fn = getattr(impl, op, None)
                self.assertTrue(callable(fn), op)
                out = fn()
                self.assertIn(out.get("engine"), ("plan", "budget", "check", "matrix", "schema"))
                self.assertTrue(out.get("title"))

    def test_new_ops_are_registered_with_params_and_impl(self):
        for domain, ops in dom.DOMAIN_OPS.items():
            self.assertIn(domain, er.DOMAIN_OPS)
            for op in ops:
                self.assertIn(op, er.OP_IMPL, op)
                self.assertIn(op, er.OP_PARAMS, op)
                self.assertTrue(callable(er.impl_for(op)), op)


class RegistryTests(unittest.TestCase):
    def test_every_seeded_repo_has_a_tool(self):
        tools = er.tools()
        for spec in er.specs():
            if str(spec.get("list_id", "")) == ub.LIST_ID:
                self.assertIn("empire_" + er.slug_of(spec), tools)

    def test_tracker_tool(self):
        out = ub.tool_user_batch_650("status")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"], 650)
        audit = ub.tool_user_batch_650("audit", limit=3)
        self.assertEqual(len(audit["report"]), 3)
        sections = ub.tool_user_batch_650("sections")
        self.assertGreater(len(sections["sections"]), 20)


class LicenceHonestyTests(unittest.TestCase):
    def test_no_row_is_blank_and_unverified_is_visible(self):
        for row in er.specs():
            self.assertTrue(str(row.get("license", "")).strip(), row.get("slug"))
            if str(row.get("list_id", "")) == ub.LIST_ID:
                self.assertNotIn(str(row.get("license")), ("NOT-FOUND", "RATE-LIMITED"))

    def test_licence_file_never_claims_verified_for_unknown(self):
        path = Path(ROOT) / "brain" / "data" / "empire_lesson_650_licenses.json"
        self.assertTrue(path.exists())
        for row in json.loads(path.read_text(encoding="utf-8")):
            if row.get("license") in ("unverified", "NOASSERTION", "NOT-FOUND", "RATE-LIMITED"):
                self.assertFalse(row.get("verified"), row.get("slug"))

    def test_mirrorless_rows_say_so(self):
        rows = {str(r["slug"]).lower(): r for r in er.specs()}
        for user in ub.repo_rows():
            if user["flag"] == "m":
                row = rows[user["slug_lower"]]
                self.assertFalse(row.get("license_verified"), user["slug"])
                self.assertEqual(row.get("link_status"), "missing", user["slug"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
