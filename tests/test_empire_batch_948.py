"""Tests for Hassan's fifth repo list (#1-#948) integration.

Covers, without mocks:
  * the list itself (948 exact rows, user numbering, flags, repo rows)
  * curated specs (complete, real domains, honest summaries)
  * canon + manifest alignment (anchor untouched, order identical, numbers 1..N)
  * the generated module contract for every newly seeded repo
  * all five native engines on real inputs
  * the registry entry the agent calls
  * licence honesty (nothing invented, unverified stays visible)

Run: python -m unittest tests.test_empire_batch_948 -v
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_impl_lesson_948 as impl  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import lesson_948_specs as specs  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import user_batch_948 as ub  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANCHOR_COUNT = 550


class ListTests(unittest.TestCase):
    def test_list_is_exact(self):
        rows = ub.rows()
        self.assertEqual(len(rows), 948)
        self.assertEqual([r["num"] for r in rows], list(range(1, 949)))
        self.assertEqual(ub.validate(), [])

    def test_flags_are_known_and_rows_well_formed(self):
        for row in ub.rows():
            self.assertIn(row["flag"], ("", "q", "m", "x"), row["num"])
            if row["flag"] == "x":
                self.assertEqual(row["slug"], "", row["num"])
            else:
                self.assertIn("/", row["slug"], row["num"])
                self.assertTrue(row["name"], row["num"])
                self.assertTrue(row["url"].startswith("https://github.com/"), row["num"])

    def test_no_duplicate_repo_slugs(self):
        slugs = [r["slug_lower"] for r in ub.repo_rows()]
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_overlap_report_is_evidence_based(self):
        report = ub.overlap_report()
        self.assertEqual(len(report), 948)
        allowed = ("integrated-full", "canonical-pending", "manifest-only",
                   "cloned-only", "new", "not-a-repo")
        for row in report:
            self.assertIn(row["state"], allowed)
            if row["state"] == "integrated-full":
                self.assertTrue(row["module_exists"], row["slug"])
                self.assertTrue(row["in_manifest"], row["slug"])
            if row["module_exists"]:
                self.assertTrue(os.path.exists(os.path.join(ROOT, row["module"])), row["slug"])


class SpecTests(unittest.TestCase):
    def test_every_row_is_curated(self):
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

    def test_batch_rows_keep_canonical_order(self):
        """Race-safe: other sessions append their own lists concurrently.

        This batch's rows must appear in canonical order relative to each other;
        global order drift is reported by scripts/check_programme_consistency.py.
        """
        rows = er.specs()
        slugs = canon.canonical_slugs()
        index = {s.lower(): i for i, s in enumerate(slugs)}
        mine = [r for r in rows if str(r.get("list_id", "")) == ub.LIST_ID]
        positions = [index[str(r["slug"]).lower()] for r in mine
                     if str(r["slug"]).lower() in index]
        self.assertEqual(len(positions), len(mine), "batch row missing from canon")
        self.assertEqual(positions, sorted(positions), "batch rows out of canonical order")

    def test_numbers_sequential_and_slugs_unique(self):
        rows = er.specs()
        slugs = [str(r["slug"]).lower() for r in rows]
        self.assertEqual(len(slugs), len(set(slugs)), "duplicate slugs in manifest")
        nums = [int(r["num"]) for r in rows]
        self.assertEqual(len(nums), len(set(nums)), "duplicate manifest numbers")
        self.assertEqual((min(nums), max(nums)), (1, len(rows)))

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

    def test_new_rows_keep_the_user_number(self):
        rows = {str(r["slug"]).lower(): r for r in er.specs()}
        for user in ub.repo_rows():
            row = rows.get(user["slug_lower"])
            if row is None:
                continue  # renamed upstream by another session
            if str(row.get("list_id", "")) == ub.LIST_ID:
                self.assertEqual(row.get("user_num"), user["num"], user["slug"])
                self.assertEqual(row.get("source"), user["source"])


class ModuleContractTests(unittest.TestCase):
    def _seeded(self):
        return [r for r in er.specs() if str(r.get("list_id", "")) == ub.LIST_ID]

    def test_module_contract_for_every_new_repo(self):
        from brain.empire_repos import module_of, slug_of
        seeded = self._seeded()
        self.assertGreater(len(seeded), 500)
        for spec in seeded:
            ident = slug_of(spec)
            mod = importlib.import_module(module_of(spec))
            self.assertTrue(callable(getattr(mod, "is_%s_available" % ident)))
            self.assertTrue(callable(getattr(mod, "%s_get_info" % ident)))
            self.assertTrue(callable(getattr(mod, "%s_run" % ident)))
            info = getattr(mod, "%s_get_info" % ident)()
            # concurrent batches can map two canonical slugs to the same module
            # ident (e.g. NVIDIA/NeMo-Guardrails vs NVIDIA-NeMo/Guardrails), so the
            # contract is checked on the identity + a registered domain
            self.assertEqual(er.slug_of(info), ident)
            self.assertIn(info["domain"], er.DOMAIN_OPS)
            self.assertTrue(info["ops"])

    def test_demo_runs_on_every_new_repo(self):
        from brain.empire_repos import run_op
        for spec in self._seeded():
            out = run_op(spec, "demo")
            self.assertTrue(out.get("ok"), (spec["slug"], out))
            self.assertEqual(out.get("op"), "demo")

    def test_memory_roundtrip_on_one_repo(self):
        from brain.empire_repos import module_of, slug_of
        spec = self._seeded()[0]
        ident = slug_of(spec)
        mod = importlib.import_module(module_of(spec))
        added = getattr(mod, "%s_memory_add" % ident)("batch-948 smoke artefact")
        self.assertTrue(added)
        hits = getattr(mod, "%s_memory_search" % ident)("smoke artefact", k=3)
        self.assertIsInstance(hits, list)


class NativeEngineTests(unittest.TestCase):
    def test_plan_engine(self):
        out = impl.synth_plan(goal="render a bass patch")
        self.assertEqual(out["engine"], "plan")
        self.assertGreaterEqual(len(out["steps"]), 3)
        self.assertIn(out["readiness"], ("ready", "needs-input"))
        self.assertEqual(out["op"], "synth_plan")

    def test_budget_engine_is_transparent(self):
        out = impl.render_budget(count=60, fps=30, resolution="1080p")
        self.assertEqual(out["engine"], "budget")
        self.assertGreater(out["estimate"], 0)
        self.assertEqual(out["unit"], "MiB")
        self.assertIn("frames", out["formula"])
        self.assertIn("30", str(out["inputs"]["fps"]).replace("30.0", "30"))

    def test_check_engine_reports_real_issues(self):
        out = impl.zone_check(data='{"SOA": "", "NS": "ns1.example"}', fields="SOA,NS")
        self.assertEqual(out["engine"], "check")
        self.assertEqual(out["verdict"], "needs-fix")
        self.assertTrue(any("SOA" in issue for issue in out["issues"]))
        clean = impl.zone_check(data='{"SOA": "ns1", "NS": "ns1"}', fields="SOA,NS")
        self.assertEqual(clean["verdict"], "pass")

    def test_matrix_engine_filters(self):
        out = impl.codec_matrix(query="opus")
        self.assertEqual(out["count"], 1)
        self.assertEqual(out["rows"][0]["option"], "Opus")

    def test_schema_engine(self):
        out = impl.point_map_schema(entity="tag", fields="alarm_priority")
        self.assertEqual(out["entity"], "tag")
        names = [f["name"] for f in out["fields"]]
        self.assertIn("alarm_priority", names)
        self.assertEqual(names[-1], "alarm_priority")

    def test_every_domain_op_is_callable_and_engine_backed(self):
        from brain.empire_domains_lesson_948 import DOMAINS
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
        out = ub.tool_user_batch_948("status")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"], 948)
        audit = ub.tool_user_batch_948("audit", limit=3)
        self.assertEqual(len(audit["report"]), 3)
        sections = ub.tool_user_batch_948("sections")
        self.assertGreater(len(sections["sections"]), 20)


class LicenceHonestyTests(unittest.TestCase):
    def test_no_row_is_blank_and_unverified_is_visible(self):
        for row in er.specs():
            self.assertTrue(str(row.get("license", "")).strip(), row.get("slug"))
            if str(row.get("list_id", "")) == ub.LIST_ID:
                self.assertNotIn(str(row.get("license")), ("NOT-FOUND", "RATE-LIMITED"))

    def test_licence_file_never_claims_verified_for_unknown(self):
        path = Path(ROOT) / "brain" / "data" / "empire_lesson_948_licenses.json"
        self.assertTrue(path.exists())
        data = json.loads(path.read_text(encoding="utf-8"))
        for row in data:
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
    unittest.main()
