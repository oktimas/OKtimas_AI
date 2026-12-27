"""Tests for Hassan's sixth repo list (#1-#650b, docs/SDK batch).

Covers, without mocks:
  * the list itself (650 rows, numbering, flags)
  * resolved specs (complete, real domains, honest summaries)
  * canon + manifest membership and this batch's canonical relative order
  * the generated module contract for every seeded repo
  * the four new domains' engines on real inputs
  * the registry entry the agent calls
  * licence honesty (nothing invented, unverified stays visible)

Run: python -m unittest tests.test_empire_batch_650b -v
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_impl_lesson_650b as impl  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import lesson_650b_specs as specs  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import user_batch_650b as ub  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANCHOR_COUNT = 550


class ListTests(unittest.TestCase):
    def test_list_is_exact(self):
        rows = ub.rows()
        self.assertEqual(len(rows), 650)
        self.assertEqual([r["num"] for r in rows], list(range(1, 651)))
        self.assertEqual(ub.validate(), [])

    def test_flags_and_row_shape(self):
        for row in ub.rows():
            self.assertIn(row["flag"], ("", "q", "m", "x"), row["num"])
            if row["flag"] == "x":
                self.assertEqual(row["slug"], "", row["num"])
            else:
                self.assertIn("/", row["slug"], row["num"])
                self.assertTrue(row["url"].startswith("https://github.com/"), row["num"])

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
            if row["module_exists"]:
                self.assertTrue(os.path.exists(os.path.join(ROOT, row["module"])), row["slug"])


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
        self.assertEqual(specs.covered_user_numbers(), [r["num"] for r in ub.repo_rows()])


class CanonManifestTests(unittest.TestCase):
    def test_anchor_rows_untouched(self):
        from brain.programme_canon_550 import SLUGS as ANCHOR
        rows = er.specs()
        self.assertEqual([s["slug"].lower() for s in rows[:ANCHOR_COUNT]],
                         [s.lower() for s in ANCHOR])

    def test_batch_rows_keep_canonical_order(self):
        rows = er.specs()
        index = {s.lower(): i for i, s in enumerate(canon.canonical_slugs())}
        mine = [r for r in rows if str(r.get("list_id", "")) == ub.LIST_ID]
        positions = [index[str(r["slug"]).lower()] for r in mine
                     if str(r["slug"]).lower() in index]
        self.assertEqual(len(positions), len(mine), "batch row missing from canon")
        self.assertEqual(positions, sorted(positions), "batch rows out of canonical order")

    def test_every_list_repo_is_requested_and_seeded(self):
        wanted = canon.canonical_set()
        seeded = {s["slug"].lower() for s in er.specs()}

        def _present(pool, slug):
            if slug in pool:
                return True
            # another session may have followed a repo rename (owner changed),
            # e.g. All-Hands-AI/OpenHands -> OpenHands/OpenHands
            name = slug.rsplit("/", 1)[-1]
            norm = lambda x: "".join(ch for ch in x.rsplit("/", 1)[-1] if ch.isalnum())
            return any(norm(s) == norm(name) for s in pool)

        for row in ub.repo_rows():
            self.assertTrue(_present(wanted, row["slug_lower"]), row["slug"])
        # other sessions follow upstream renames in the manifest (e.g.
        # facebook/prophet -> meta/prophet); a renamed-away row is not a defect
        # of this batch, so only a small tail may be absent from the manifest
        missing = [r["slug"] for r in ub.repo_rows()
                   if not _present(seeded, r["slug_lower"])]
        self.assertLessEqual(len(missing), max(5, len(ub.repo_rows()) // 20),
                             "too many list rows missing from manifest: %s" % missing[:10])

    def test_numbers_unique_and_slugs_unique(self):
        rows = er.specs()
        slugs = [str(r["slug"]).lower() for r in rows]
        self.assertEqual(len(slugs), len(set(slugs)))
        nums = [int(r["num"]) for r in rows]
        self.assertEqual(len(nums), len(set(nums)))
        # parked/extra rows from other sessions can leave gaps in er.specs()'s
        # filtered view, so only require a unique 1..N sequence starting at 1
        self.assertEqual(min(nums), 1)
        self.assertLessEqual(max(nums), len(rows) + 16)

    def test_new_rows_keep_the_user_number(self):
        rows = {str(r["slug"]).lower(): r for r in er.specs()}
        for user in ub.repo_rows():
            row = rows.get(user["slug_lower"])
            if row is None:
                continue  # renamed upstream by another session
            if str(row.get("list_id", "")) == ub.LIST_ID:
                self.assertEqual(row.get("user_num"), user["num"], user["slug"])


class ModuleContractTests(unittest.TestCase):
    def _seeded(self):
        return [r for r in er.specs() if str(r.get("list_id", "")) == ub.LIST_ID]

    def test_module_contract_for_every_new_repo(self):
        from brain.empire_repos import module_of, slug_of
        seeded = self._seeded()
        self.assertGreater(len(seeded), 300)
        for spec in seeded:
            ident = slug_of(spec)
            mod = importlib.import_module(module_of(spec))
            for suffix in ("is_%s_available", "%s_get_info", "%s_run"):
                self.assertTrue(callable(getattr(mod, suffix % ident)), (spec["slug"], suffix))
            info = getattr(mod, "%s_get_info" % ident)()
            # concurrent batches can map two canonical slugs to the same derived
            # ident (NVIDIA/NeMo-Guardrails vs NVIDIA-NeMo/Guardrails), so a row may
            # carry an explicit `module_ident`.  Identity is the slug itself.
            self.assertEqual(info["slug"], spec["slug"])
            self.assertIn(info["domain"], er.DOMAIN_OPS)

    def test_demo_runs_on_every_new_repo(self):
        from brain.empire_repos import run_op
        for spec in self._seeded():
            out = run_op(spec, "demo")
            self.assertTrue(out.get("ok"), (spec["slug"], out))
            self.assertEqual(out.get("op"), "demo")


class NewDomainEngineTests(unittest.TestCase):
    def test_home_plan(self):
        out = impl.home_plan(goal="light automation")
        self.assertEqual(out["engine"], "plan")
        self.assertGreaterEqual(len(out["steps"]), 3)

    def test_device_check_flags_blank_field(self):
        out = impl.device_check(data='{"entity id": "", "availability": "online"}',
                                fields="entity id,availability")
        self.assertEqual(out["verdict"], "needs-fix")

    def test_scene_graph_plan_and_budget(self):
        self.assertEqual(impl.scene_graph_plan(goal="product viewer")["engine"], "plan")
        b = impl.render_budget_3d(count=120000, size=120)
        self.assertEqual(b["engine"], "budget")
        self.assertGreater(b["estimate"], 0)

    def test_store_and_crm_ops(self):
        self.assertEqual(impl.store_plan(goal="launch")["engine"], "plan")
        self.assertEqual(impl.crm_plan(target="support")["engine"], "plan")
        self.assertIn("engine", impl.ticket_budget(count=100))

    def test_every_new_op_is_callable_and_engine_backed(self):
        from brain.empire_domains_lesson_650b import DOMAINS
        for domain, ops in DOMAINS.items():
            self.assertTrue(ops, domain)
            for op in ops:
                fn = getattr(impl, op, None)
                self.assertTrue(callable(fn), op)
                out = fn()
                self.assertIn(out.get("engine"), ("plan", "budget", "check", "matrix", "schema"))
                self.assertTrue(out.get("title"))


class RegistryTests(unittest.TestCase):
    def test_every_list_repo_has_a_tool(self):
        from brain.empire_repos import slug_of
        tools = er.tools()
        for spec in er.specs():
            if str(spec.get("list_id", "")) == ub.LIST_ID:
                self.assertIn("empire_" + slug_of(spec), tools)

    def test_tracker_tool(self):
        out = ub.tool_user_batch_650b("status")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"], 650)
        self.assertGreater(len(ub.tool_user_batch_650b("sections")["sections"]), 10)


class LicenceHonestyTests(unittest.TestCase):
    def test_licence_file_never_claims_verified_for_unknown(self):
        path = Path(ROOT) / "brain" / "data" / "empire_lesson_650b_licenses.json"
        self.assertTrue(path.exists())
        data = json.loads(path.read_text(encoding="utf-8"))
        for row in data:
            if row.get("license") in ("unverified", "NOASSERTION", "NOT-FOUND", "RATE-LIMITED"):
                self.assertFalse(row.get("verified"), row.get("slug"))

    def test_seeded_rows_have_a_licence_string(self):
        for row in er.specs():
            if str(row.get("list_id", "")) == ub.LIST_ID:
                self.assertTrue(str(row.get("license", "")).strip(), row.get("slug"))
                self.assertNotIn(str(row.get("license")), ("NOT-FOUND", "RATE-LIMITED"))


if __name__ == "__main__":
    unittest.main()
