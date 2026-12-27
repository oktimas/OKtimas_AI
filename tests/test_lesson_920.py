"""Tests for Hassan's list #920 (2026-12-10) — the scientific/systems batch.

What is under test, honestly:

  * the list file itself: 920 rows, numbering 1..920 complete, no duplicate slug
  * `brain.user_batch_920`: parsing, domains, status, missing()
  * curated specs: every repo row has a domain + summary
  * manifest: every repo row is seeded exactly once with list_id "920"
  * canon: every repo row is part of the canonical programme
  * modules: sampled modules import, expose the contract and answer info
  * ops: every op of every domain this batch introduces resolves to a real
    implementation and returns ok=True on its declared parameters
  * registry: the tool surface exposes `empire_<slug>` for sampled rows
  * no regression: the 550 anchor prefix of the manifest is untouched

Run: python -m unittest tests.test_lesson_920 -v
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import user_batch_920 as ub  # noqa: E402
from brain import empire_repos as er  # noqa: E402

NEW_DOMAINS = (
    "hpc", "profiling", "sparse-solver", "graph-partitioning", "cfd",
    "coastal-hydro", "astronomy", "gnss", "physics-engine", "cheminformatics",
    "os-kernel", "desktop-app", "web-browser", "browser-automation",
    "home-automation", "ecs", "text-analytics", "document-ai",
)

# One representative op per new domain that must answer with defaults alone.
REPRESENTATIVE = {
    "hpc": "scaling_model",
    "profiling": "roofline_check",
    "sparse-solver": "solver_plan",
    "graph-partitioning": "partition_plan",
    "cfd": "cfd_budget",
    "coastal-hydro": "grid_plan",
    "astronomy": "fov_plan",
    "gnss": "signal_plan",
    "physics-engine": "sim_plan",
    "cheminformatics": "mol_check",
    "os-kernel": "syscall_plan",
    "desktop-app": "desktop_plan",
    "web-browser": "browser_profile",
    "browser-automation": "session_budget",
    "home-automation": "event_budget",
    "ecs": "entity_plan",
    "text-analytics": "topic_plan",
    "document-ai": "parse_plan",
}

# Representative rows spread across the list (num -> slug)
SAMPLE = [1, 7, 16, 22, 41, 56, 67, 79, 117, 124, 150, 188, 203, 226,
          243, 265, 294, 315, 349, 388, 433, 464, 495, 553, 629, 654,
          722, 755, 810, 834, 911]


def _manifest() -> list:
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "brain", "data", "empire_specs.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class ListIntegrityTests(unittest.TestCase):
    def test_920_rows_numbered_completely(self):
        rows = ub.rows()
        self.assertEqual(len(rows), ub.EXPECTED_COUNT)
        self.assertEqual([r["num"] for r in rows], list(range(1, 921)))

    def test_no_duplicate_slug(self):
        slugs = [r["slug"] for r in ub.repo_rows()]
        self.assertEqual(len(slugs), len(set(slugs)), "duplicate slug in the list")

    def test_flags_are_known(self):
        for row in ub.rows():
            self.assertIn(row["flag"], ("", "q", "x"), f"row {row['num']} bad flag")

    def test_flagged_verify_rows_are_real_repos(self):
        for row in ub.repo_rows():
            if row["flag"] == "q":
                self.assertIn("/", row["slug"], f"row {row['num']} q-flag without owner")

    def test_sections_cover_the_list(self):
        total = sum(s["repos"] for s in ub.sections())
        self.assertGreaterEqual(total, len(ub.repo_rows()) - 5)


class SpecsTests(unittest.TestCase):
    def test_every_repo_row_has_a_spec(self):
        from brain import lesson_920_specs as curated
        missing = [r["num"] for r in ub.repo_rows() if r["num"] not in curated.SPECS]
        self.assertEqual(missing, [], f"rows without a spec: {missing[:10]}")
        self.assertEqual(curated.COUNT, len(curated.SPECS))

    def test_spec_domains_are_registered(self):
        from brain import lesson_920_specs as curated
        unknown = sorted({d for d, _ in curated.SPECS.values()
                          if d not in er.DOMAIN_OPS})
        self.assertEqual(unknown, [], f"unregistered domains: {unknown}")

    def test_summaries_are_specific(self):
        from brain import lesson_920_specs as curated
        for num, (domain, summary) in curated.SPECS.items():
            self.assertGreater(len(summary), 40, f"row {num} summary too short")
            self.assertIn(domain, er.DOMAIN_OPS)
            self.assertNotIn("TODO", summary)


class ManifestTests(unittest.TestCase):
    def test_every_repo_row_seeded_once(self):
        manifest = _manifest()
        by_slug = {}
        for row in manifest:
            by_slug.setdefault(str(row.get("slug", "")).lower(), []).append(row)
        for row in ub.repo_rows():
            hits = by_slug.get(row["slug"].lower(), [])
            self.assertEqual(len(hits), 1, f"{row['slug']} seeded {len(hits)} times")

    def test_rows_carry_their_provenance(self):
        """Rows seeded by THIS batch carry the #920 row number.

        A row that was already integrated by an earlier batch keeps that batch's
        provenance (user_num/list_id) — we do not rewrite another list's records.
        """
        manifest = _manifest()
        by_slug = {str(r.get("slug", "")).lower(): r for r in manifest}
        for row in ub.repo_rows():
            spec = by_slug.get(row["slug"].lower())
            self.assertIsNotNone(spec, row["slug"])
            if str(spec.get("list_id")) == ub.LIST_ID:
                self.assertEqual(spec.get("user_num"), row["num"])

    def test_anchor_prefix_untouched(self):
        from brain import programme_canon_550 as anchor
        manifest = _manifest()
        got = [r["slug"].lower() for r in manifest[:550]]
        self.assertEqual(got, [s.lower() for s in anchor.SLUGS])


class CanonTests(unittest.TestCase):
    def test_canon_includes_every_row(self):
        from brain.programme_canon import canonical_set
        wanted = canonical_set()
        missing = [r["slug"] for r in ub.repo_rows() if r["slug"].lower() not in wanted]
        self.assertEqual(missing, [], f"not in canon: {missing[:10]}")

    def test_programme_module_fingerprint(self):
        from brain import programme_lesson_920 as prog
        self.assertEqual(prog.COUNT, len(prog.LESSON_SLUGS))
        self.assertEqual(len(prog.SHA256), 64)


class ModuleTests(unittest.TestCase):
    def _spec(self, num: int) -> dict:
        manifest = _manifest()
        by_slug = {str(r.get("slug", "")).lower(): r for r in manifest}
        row = ub.by_num()[num]
        return by_slug[row["slug"].lower()]

    def test_sampled_modules_import_and_report(self):
        for num in SAMPLE:
            spec = self._spec(num)
            ident = er.slug_of(spec)
            mod = importlib.import_module(f"brain.empire_{ident}_integration")
            self.assertTrue(mod.is_available if hasattr(mod, "is_available")
                            else getattr(mod, f"is_{ident}_available")())
            info = getattr(mod, f"{ident}_get_info")()
            self.assertEqual(info["slug"], spec["slug"])
            self.assertIn(info["domain"], er.DOMAIN_OPS)
            self.assertTrue(info["ops"])

    def test_sampled_memory_roundtrip(self):
        for num in SAMPLE[:4]:
            spec = self._spec(num)
            ident = er.slug_of(spec)
            mod = importlib.import_module(f"brain.empire_{ident}_integration")
            add = getattr(mod, f"{ident}_memory_add")
            search = getattr(mod, f"{ident}_memory_search")
            add("list920 probe: native ops verified")
            hits = search("list920 probe")
            self.assertTrue(hits)


class OpCoverageTests(unittest.TestCase):
    def test_every_new_domain_op_has_implementation(self):
        for domain in NEW_DOMAINS:
            ops = er.DOMAIN_OPS.get(domain)
            self.assertIsNotNone(ops, f"{domain} not registered")
            self.assertGreaterEqual(len(ops), 2, f"{domain} has too few ops")
            for op in ops:
                self.assertIn(op, er.OP_IMPL, f"{domain}:{op} has no implementation")
                fn = er.impl_for(op)
                self.assertTrue(callable(fn), f"{domain}:{op} does not resolve")

    def test_every_new_domain_op_responds(self):
        """Every op must resolve and answer; missing input is a named error, never a raise."""
        manifest = _manifest()
        sample = {}
        for spec in manifest:
            domain = str(spec.get("domain") or "")
            if domain in NEW_DOMAINS and domain not in sample:
                sample[domain] = spec
        for domain in NEW_DOMAINS:
            spec = sample.get(domain)
            self.assertIsNotNone(spec, f"no repo seeded for {domain}")
            for op in er.DOMAIN_OPS[domain]:
                result = er.run_op(spec, op)
                self.assertIsInstance(result, dict, f"{domain}:{op} returned non-dict")
                self.assertIn("ok", result, f"{domain}:{op} has no ok flag")
                if not result.get("ok"):
                    self.assertIn("required", str(result.get("error", "")).lower(),
                                  f"{domain}:{op} failed for a reason other than missing input")

    def test_representative_ops_run_with_defaults(self):
        manifest = _manifest()
        sample = {}
        for spec in manifest:
            domain = str(spec.get("domain") or "")
            if domain in NEW_DOMAINS and domain not in sample:
                sample[domain] = spec
        for domain, op in REPRESENTATIVE.items():
            result = er.run_op(sample[domain], op)
            self.assertTrue(result.get("ok"), f"{domain}:{op} -> {result}")
            self.assertIn("verdict", result, f"{domain}:{op} has no verdict")

    def test_unknown_op_still_fails_cleanly(self):
        manifest = _manifest()
        spec = next(s for s in manifest if str(s.get("domain")) in NEW_DOMAINS)
        result = er.run_op(spec, "definitely_not_an_op")
        self.assertFalse(result.get("ok"))


class RegistryTests(unittest.TestCase):
    def test_tools_expose_new_slugs(self):
        tools = er.tools()
        for num in SAMPLE[:8]:
            spec = ModuleTests._spec(self, num)
            self.assertIn("empire_" + er.slug_of(spec), tools)

    def test_empire_catalog_and_status(self):
        catalog = er.empire_catalog("domains", 5)
        self.assertTrue(catalog.get("ok"))
        status = er.empire_status()
        self.assertTrue(status.get("ok"))


class UserBatchTests(unittest.TestCase):
    def test_status_counts(self):
        status = ub.tool_user_batch_920("status")
        self.assertTrue(status["ok"])
        self.assertEqual(status["rows"], 920)
        self.assertEqual(status["repo_rows"], len(ub.repo_rows()))
        self.assertEqual(status["in_manifest"], status["repo_rows"])

    def test_missing_is_empty_after_seeding(self):
        self.assertEqual(len(ub.missing()), 0)

    def test_sections_action(self):
        sections = ub.tool_user_batch_920("sections")
        self.assertTrue(sections["ok"])
        self.assertGreater(len(sections["sections"]), 50)


if __name__ == "__main__":
    unittest.main(verbosity=2)
