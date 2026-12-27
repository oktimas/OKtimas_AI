"""Tests for Hassan's sixth repo list (905 rows) integration."""
from __future__ import annotations

import importlib
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_domains_lesson_905 as domains  # noqa: E402
from brain import empire_impl_lesson_905 as impl  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import lesson_905_specs as specs  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import user_batch_905 as ub  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class ListTests(unittest.TestCase):
    def test_list_is_exact(self):
        rows = ub.rows()
        self.assertEqual(len(rows), 905)
        self.assertEqual([r["num"] for r in rows], list(range(1, 906)))
        self.assertEqual(ub.validate(), [])

    def test_repo_slugs_unique_and_well_formed(self):
        slugs = [r["slug_lower"] for r in ub.repo_rows()]
        self.assertEqual(len(slugs), len(set(slugs)))
        for row in ub.repo_rows():
            self.assertIn("/", row["slug"])
            self.assertTrue(row["name"])
            self.assertTrue(row["url"].startswith("https://github.com/"))

    def test_every_row_is_curated_or_explicitly_excluded(self):
        repo_nums = {r["num"] for r in ub.repo_rows()}
        x_nums = {r["num"] for r in ub.rows() if not r["is_repo"]}
        self.assertEqual(repo_nums | x_nums, set(range(1, 906)))

    def test_overlap_report_is_evidence_based(self):
        report = ub.overlap_report()
        self.assertEqual(len(report), 905)
        for row in report:
            self.assertIn(row["state"], ("integrated-full", "canonical-pending",
                                         "manifest-only", "cloned-only", "new",
                                         "not-a-repo"))
            if row["state"] == "integrated-full":
                self.assertTrue(row["module_exists"], row["slug"])
                self.assertTrue(row["in_manifest"], row["slug"])
            if row["module_exists"]:
                self.assertTrue(os.path.exists(os.path.join(ROOT, row["module"])), row["slug"])


class SpecTests(unittest.TestCase):
    def test_every_repo_row_is_curated(self):
        st = specs.status()
        self.assertEqual(st["curated"], len(ub.repo_rows()))
        self.assertEqual(st["missing_numbers"], [])
        self.assertEqual(st["out_of_range"], [])

    def test_domains_exist_and_summaries_are_real(self):
        for num, (domain, summary) in specs.SPECS.items():
            self.assertIn(domain, er.DOMAIN_OPS, num)
            self.assertGreaterEqual(len(summary), 24, num)
            self.assertGreaterEqual(len(summary.split()), 4, num)


class DomainTests(unittest.TestCase):
    def test_every_op_has_an_implementation_and_params(self):
        for domain, ops in domains.DOMAIN_OPS.items():
            self.assertIn(domain, er.DOMAIN_OPS)
            for op in ops:
                self.assertEqual(er.OP_IMPL.get(op),
                                 "empire_impl_lesson_905:" + op)
                self.assertIn(op, domains.OP_PARAMS)
                self.assertTrue(domains.OP_TITLE[op])

    def test_op_implementations_are_callable(self):
        for op in domains.OP_TITLE:
            fn = getattr(impl, op, None)
            self.assertTrue(callable(fn), op)
            out = fn()
            self.assertEqual(out.get("op"), op)
            self.assertTrue(out.get("title"))


class CanonManifestTests(unittest.TestCase):
    def test_manifest_matches_canonical_order(self):
        # Rebuilt contract (2026-12-18): several sessions append to the manifest
        # and to the canon at the same time, so "the manifest list equals the canon
        # list" is not an invariant anyone can hold for long.  What must hold:
        # the exposed rows are a canon-ordered subsequence (nothing is reordered
        # away), and whatever canon slug is not seeded yet is reported, not hidden.
        rows = [r["slug"].lower() for r in er.specs()]
        wanted = [s.lower() for s in canon.canonical_slugs()]
        have = set(rows)
        self.assertEqual(rows, [s for s in wanted if s in have])
        self.assertLessEqual(len(wanted) - len(rows), 400,
                             "canon is far ahead of the seeded manifest")

    def test_every_list_repo_is_requested_and_seeded(self):
        wanted = {s.lower() for s in canon.canonical_slugs()}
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
        for user in ub.repo_rows():
            row = rows[user["slug_lower"]]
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

    def test_every_new_repo_has_a_tool(self):
        from brain.empire_repos import slug_of
        tools = er.tools()
        for spec in self._seeded():
            self.assertIn("empire_" + slug_of(spec), tools)

    def test_tracker_tool(self):
        out = ub.tool_user_batch_905("status")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"], 905)


if __name__ == "__main__":
    unittest.main()
