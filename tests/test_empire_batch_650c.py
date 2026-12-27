"""Tests for Hassan's eighth repo list (#1-#650c, AI serving/RAG/MCP batch).

Covers, without mocks:
  * the list itself (650 rows, numbering, flags)
  * resolution honesty — every row is direct, alias or explicitly "no upstream",
    and the counts match the evidence files on disk
  * curated specs, canon membership, manifest rows
  * the generated module contract for every seeded repo
  * the eight new domains' engines on real inputs
  * the registry entry the agent calls
  * licence honesty (nothing invented, `unverified` stays visible)

Run: python -m unittest tests.test_empire_batch_650c -v
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_impl_lesson_650c as impl  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import lesson_650c_specs as specs  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import user_batch_650c as ub  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
NEW_DOMAINS = ("ai-gateway", "spreadsheet", "erp-suite", "email-marketing",
               "feature-flags", "desktop-automation", "notification", "game-library")


class ListTests(unittest.TestCase):
    def test_list_is_exact(self):
        rows = ub.rows()
        self.assertEqual(len(rows), 650)
        self.assertEqual([r["num"] for r in rows], list(range(1, 651)))

    def test_flags_are_known(self):
        for row in ub.rows():
            self.assertIn(row["flag"], ("", "q", "x"), row["num"])

    def test_every_row_resolves_to_one_of_three_states(self):
        for row in ub.rows():
            self.assertIn(row["how"], ("direct", "alias", "none"), row["num"])
            if row["how"] == "none":
                self.assertEqual(row["slug"], "", row["num"])
                self.assertTrue(row.get("reason"), row["num"])
            else:
                self.assertIn("/", row["slug"], row["num"])

    def test_resolution_counts_match_evidence(self):
        check = json.loads((ROOT / "brain" / "data" / "empire_batch_650c_url_check.json")
                           .read_text(encoding="utf-8"))["rows"]
        alias = json.loads((ROOT / "brain" / "data" / "empire_batch_650c_aliases.json")
                           .read_text(encoding="utf-8"))["aliases"]
        st = ub.status()
        self.assertEqual(st["rows"], 650)
        self.assertEqual(st["resolved_direct"], sum(1 for v in check.values() if v.get("status") == "ok"))
        self.assertEqual(st["resolved_alias"], len(alias))
        self.assertEqual(st["resolved_direct"] + st["resolved_alias"] + st["no_upstream"], 650)

    def test_unique_slugs_are_deduped_case_insensitively(self):
        slugs = [r["slug"].lower() for r in ub.repo_rows()]
        self.assertEqual(ub.status()["unique_slugs"], len(set(slugs)))

    def test_no_invented_alias(self):
        """Every alias must have been verified (it lives in the verified file)."""
        verified = json.loads((ROOT / "brain" / "data" / "empire_batch_650c_aliases.json")
                              .read_text(encoding="utf-8"))["aliases"]
        for row in ub.rows():
            if row["how"] == "alias":
                self.assertIn(str(row["num"]), verified)
                self.assertEqual(row["slug"], verified[str(row["num"])]["slug"])

    def test_sections_cover_the_whole_list(self):
        covered = set()
        for sec in ub.sections():
            covered.update(range(sec["from"], sec["to"] + 1))
        self.assertEqual(covered, set(range(1, 651)))


class SpecTests(unittest.TestCase):
    def test_every_resolved_row_has_a_spec(self):
        for row in ub.repo_rows():
            self.assertIn(row["num"], specs.SPECS, row["slug"])

    def test_spec_domains_are_real(self):
        for num, (domain, summary) in specs.SPECS.items():
            self.assertIn(domain, er.DOMAIN_OPS, f"{num}:{domain}")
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
        """A slug that an earlier list already bridged keeps its first position —
        canon order is anchor-first, so it is not monotonic by batch."""
        slugs = [s.lower() for s in canon.canonical_slugs()]
        self.assertEqual(len(slugs), len(set(slugs)))


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(SPECS_FILE.read_text(encoding="utf-8"))

    def test_every_unique_slug_is_in_the_manifest(self):
        known = {r["slug"].lower() for r in self.rows}
        for row in ub.repo_rows():
            self.assertIn(row["slug"].lower(), known, row["slug"])

    def test_this_batch_rows_are_complete(self):
        mine = [r for r in self.rows if r.get("list_id") == "650c"]
        self.assertGreater(len(mine), 300)
        resolved = {r["slug"].lower() for r in ub.repo_rows()}
        for r in mine:
            self.assertIn(r["slug"].lower(), resolved, r["slug"])
            for key in ("num", "slug", "domain", "summary", "list_id", "user_num"):
                self.assertIn(key, r, r.get("slug"))
            self.assertIn("/", r["slug"])
            self.assertEqual(r["source"], "user list 650c (2026-12-10)")

    def test_no_duplicate_slug_in_manifest(self):
        slugs = [r["slug"].lower() for r in self.rows]
        dupes = {s for s in slugs if slugs.count(s) > 1}
        self.assertEqual(dupes, set())

    def test_license_is_never_guessed(self):
        """`verified` means "read from the real licence file".  Anything else
        must name its source, and a bare guess is never allowed."""
        for r in self.rows:
            if r.get("list_id") != "650c":
                continue
            if r.get("license_verified"):
                self.assertIn(r.get("license_source"), ("file", "git-show"), r["slug"])
                self.assertTrue(r.get("license_detail"), r["slug"])
            else:
                self.assertIn(r.get("license_source"), ("api-metadata", "none"), r["slug"])
                if r.get("license") != "unverified":
                    self.assertEqual(r.get("license_source"), "api-metadata", r["slug"])

    def test_anchor_rows_untouched(self):
        from brain.programme_canon_550 import COUNT, SLUGS
        self.assertEqual(len(SLUGS), COUNT)
        self.assertEqual([r["slug"] for r in self.rows[:COUNT]], list(SLUGS))


class ModuleContractTests(unittest.TestCase):
    def test_every_batch_row_has_a_working_module(self):
        rows = [r for r in json.loads(SPECS_FILE.read_text(encoding="utf-8"))
                if r.get("list_id") == "650c"]
        self.assertGreater(len(rows), 300)
        for r in rows:
            mod_name = "brain.empire_%s_integration" % er.slug_of(r)
            mod = importlib.import_module(mod_name)
            slug_id = er.slug_of(r)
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
            if r.get("list_id") != "650c":
                continue
            for op in er.ops_of(r):
                if op == "demo":          # demo is served by run_op itself
                    continue
                self.assertIsNotNone(er.impl_for(op), f"{r['slug']}:{op}")


class NewDomainTests(unittest.TestCase):
    def test_eight_new_domains_registered(self):
        for d in NEW_DOMAINS:
            self.assertIn(d, er.DOMAIN_OPS, d)
            self.assertGreaterEqual(len(er.DOMAIN_OPS[d]), 3, d)

    def test_impl_exposes_every_new_op(self):
        from brain.empire_domains_lesson_650c import OP_TITLE
        for op in OP_TITLE:
            self.assertTrue(callable(getattr(impl, op, None)), op)

    def test_ops_run_on_real_inputs(self):
        cases = [
            ("route_model", {"goal": "route cheap chat to a 7B model"}),
            ("cost_estimate", {"count": 10000, "size": 1.5}),
            ("sheet_plan", {"goal": "monthly revenue workbook"}),
            ("formula_check", {"data": "=SUM(A1:A9)"}),
            ("module_map", {"query": "manufacturing"}),
            ("stock_plan", {"count": 4200, "size": 12}),
            ("campaign_plan", {"goal": "launch newsletter"}),
            ("deliverability_check", {"data": "v=DMARC1; p=none"}),
            ("flag_plan", {"goal": "checkout redesign"}),
            ("rollout_pct", {"count": 5, "budget": 100}),
            ("action_plan", {"goal": "export report from ERP"}),
            ("risk_check", {"data": "delete-all-files"}),
            ("channel_plan", {"query": "critical alert"}),
            ("quiet_hours", {"data": "22:00-07:00 Asia/Karachi"}),
            ("game_scan", {"goal": "scan steam library"}),
            ("playtime_stats", {"count": 120, "size": 45}),
        ]
        for op, kw in cases:
            out = getattr(impl, op)(**kw)
            self.assertIsInstance(out, dict, op)
            self.assertTrue(out.get("ok", True), (op, out))
            self.assertIn("op", out, op)


class RegistryTests(unittest.TestCase):
    def test_tool_entry_reports_status(self):
        out = ub.tool_user_batch_650c("status")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"], 650)

    def test_tool_entry_can_resolve_one_row(self):
        out = ub.tool_user_batch_650c("resolve", num=510)
        self.assertTrue(out["ok"])
        self.assertEqual(out["slug"], "microsoft/OmniParser")
        self.assertEqual(out["how"], "alias")

    def test_unresolved_are_reported_not_hidden(self):
        out = ub.tool_user_batch_650c("unresolved")
        self.assertTrue(out["ok"])
        self.assertGreater(out["count"], 0)
        self.assertEqual(out["count"], ub.status()["no_upstream"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
