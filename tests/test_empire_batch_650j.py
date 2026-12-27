"""Tests for Hassan's twelfth repo list (#1-#650j, full-stack batch, 2026-12-16).

Covers, without mocks and without trusting this session's own claims:

  * the list itself — 650 rows, numbering 1..650, known flags
  * resolution honesty — every row is `direct` or `alias`, the counts match the
    evidence files byte for byte, and every approximation says so
  * domain vocabulary — no domain outside `empire_repos.DOMAIN_OPS` (reuse rule)
  * curated specs, canonical-programme membership, manifest rows
  * the generated module contract for every seeded repo
  * registry discovery — tool key, callable dispatcher, working demo op
  * seed idempotency — running the seeder again adds nothing
  * licence honesty — nothing invented, `unverified` stays visible

Run: python -m unittest tests.test_empire_batch_650j -v
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_repos as er          # noqa: E402
from brain import lesson_650j_specs as specs  # noqa: E402
from brain import programme_canon as canon    # noqa: E402
from brain import user_batch_650j as ub       # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
SPECS_FILE = DATA / "empire_specs.json"
CHECK_FILE = DATA / "empire_batch_650j_url_check.json"
ALIAS_FILE = DATA / "empire_batch_650j_aliases.json"


def _manifest() -> list:
    return json.loads(SPECS_FILE.read_text(encoding="utf-8"))


def _my_manifest_rows() -> list:
    return [r for r in _manifest() if str(r.get("list_id")) == ub.LIST_ID]


class ListTests(unittest.TestCase):
    def test_list_is_exact(self):
        rows = ub.rows()
        self.assertEqual(len(rows), ub.EXPECTED_COUNT)
        self.assertEqual([r["num"] for r in rows], list(range(1, ub.EXPECTED_COUNT + 1)))

    def test_flags_are_known(self):
        for row in ub.rows():
            self.assertIn(row["flag"], ("", "q", "x"), row["num"])

    def test_q_flags_are_exactly_the_check_karo_rows(self):
        # the user wrote "(check karo)" on these six rows in the pasted list
        q = [r["num"] for r in ub.rows() if r["flag"] == "q"]
        self.assertEqual(sorted(q), [92, 95, 166, 521, 605, 646])


class ResolutionTests(unittest.TestCase):
    def test_every_row_resolves_to_a_verified_upstream(self):
        for row in ub.rows():
            self.assertIn(row["how"], ("direct", "alias", "none"), row["num"])
            if row["how"] == "none":
                self.assertEqual(row["slug"], "", row["num"])
                self.assertTrue(row.get("reason"), row["num"])
            else:
                self.assertIn("/", row["slug"], row["num"])

    def test_no_invented_upstream_in_this_batch(self):
        # measured truth for this list: all 650 rows resolve
        self.assertEqual(len(ub.unresolved()), 0)
        self.assertEqual(len(ub.repo_rows()), ub.EXPECTED_COUNT)

    def test_counts_match_the_evidence_files(self):
        checks = json.loads(CHECK_FILE.read_text(encoding="utf-8"))["rows"]
        aliases = json.loads(ALIAS_FILE.read_text(encoding="utf-8"))["aliases"]
        direct = sum(1 for v in checks.values() if v.get("status") == "ok")
        rows = ub.rows()
        self.assertEqual(sum(1 for r in rows if r["how"] == "direct"), direct)
        self.assertEqual(sum(1 for r in rows if r["how"] == "alias"), len(aliases))
        self.assertEqual(direct + len(aliases), ub.EXPECTED_COUNT)

    def test_aliases_keep_the_slug_the_user_wrote(self):
        aliases = json.loads(ALIAS_FILE.read_text(encoding="utf-8"))["aliases"]
        for num, meta in aliases.items():
            self.assertTrue(meta.get("listed_as"), num)
            self.assertIn("/", meta["slug"], num)
            self.assertEqual(meta.get("method"), "verified-candidate", num)

    def test_approximations_are_flagged_and_explained(self):
        approx = [r for r in ub.repo_rows() if r.get("approximation")]
        self.assertGreater(len(approx), 0)
        for row in approx:
            alias = json.loads(ALIAS_FILE.read_text(encoding="utf-8"))["aliases"][str(row["num"])]
            self.assertTrue(alias.get("note"), row["num"])
            self.assertNotEqual(alias["slug"].lower(), alias["listed_as"].lower(), row["num"])

    def test_resolution_payload_shape(self):
        res = ub.resolution(1)
        for key in ("num", "how", "slug", "license"):
            self.assertIn(key, res)


class DomainTests(unittest.TestCase):
    def test_every_domain_exists_already(self):
        used = {ub.domain_for(r["num"]) for r in ub.repo_rows()}
        unknown = sorted(d for d in used if d not in er.DOMAIN_OPS)
        self.assertEqual(unknown, [])

    def test_overrides_are_inside_section_ranges(self):
        for num in ub.DOMAIN_OVERRIDE:
            self.assertTrue(1 <= num <= ub.EXPECTED_COUNT)

    def test_sections_cover_every_row(self):
        for num in range(1, ub.EXPECTED_COUNT + 1):
            self.assertNotEqual(ub.domain_for(num), "general", num)


class SpecAndCanonTests(unittest.TestCase):
    def test_specs_cover_every_resolved_row(self):
        for row in ub.repo_rows():
            self.assertIn(row["num"], specs.SPECS, row["num"])

    def test_spec_domain_matches_domain_for(self):
        for num, (domain, summary) in specs.SPECS.items():
            self.assertEqual(domain, ub.domain_for(num), num)
            self.assertTrue(summary.strip(), num)

    def test_specs_never_claim_upstream_execution(self):
        for num, (_d, summary) in specs.SPECS.items():
            lowered = summary.lower()
            for claim in ("runs upstream", "executes upstream", "wraps the upstream"):
                self.assertNotIn(claim, lowered, num)

    def test_every_slug_is_in_the_canonical_programme(self):
        visible = {s.lower() for s in canon.canonical_slugs()}
        missing = [r["slug"] for r in ub.repo_rows() if r["slug"].lower() not in visible]
        self.assertEqual(missing, [])

    def test_programme_module_matches_the_list(self):
        from brain import programme_lesson_650j as prog
        self.assertEqual(prog.COUNT, len({r["slug"].lower() for r in ub.repo_rows()}))
        self.assertEqual(len(prog.LESSON_SLUGS), prog.COUNT)


class ManifestTests(unittest.TestCase):
    def test_rows_are_seeded_with_this_list_id(self):
        rows = _my_manifest_rows()
        self.assertGreater(len(rows), 0)
        expected = {r["slug"].lower() for r in ub.repo_rows()} - {
            str(r.get("slug", "")).lower() for r in _manifest()
            if str(r.get("list_id")) != ub.LIST_ID}
        self.assertEqual({r["slug"].lower() for r in rows}, expected)

    def test_seed_is_idempotent(self):
        known = {str(r.get("slug", "")).lower() for r in _manifest()}
        pending = [r["slug"] for r in ub.repo_rows() if r["slug"].lower() not in known]
        self.assertEqual(pending, [])

    def test_rows_carry_domain_summary_and_licence_slot(self):
        for row in _my_manifest_rows():
            self.assertTrue(row["domain"], row["slug"])
            self.assertTrue(row["summary"], row["slug"])
            self.assertIn("license", row)
            self.assertIn("license_verified", row)
            self.assertFalse(row.get("license_verified"), row["slug"])

    def test_listed_as_is_kept_when_github_renamed_the_repo(self):
        for row in _my_manifest_rows():
            if row.get("listed_as"):
                self.assertNotEqual(row["listed_as"].lower(), row["slug"].lower(), row["slug"])


class ModuleContractTests(unittest.TestCase):
    def test_module_imports_and_exposes_the_contract(self):
        rows = _my_manifest_rows()
        self.assertGreater(len(rows), 0)
        for row in rows:
            ident = er.slug_of(row)
            mod = importlib.import_module("brain.empire_%s_integration" % ident)
            for fn in ("is_%s_available" % ident, "%s_get_info" % ident,
                       "%s_memory_add" % ident, "%s_memory_search" % ident,
                       "%s_run" % ident):
                self.assertTrue(callable(getattr(mod, fn, None)), (row["slug"], fn))

    def test_info_and_demo_op_work(self):
        rows = _my_manifest_rows()
        for row in rows[:25]:
            ident = er.slug_of(row)
            mod = importlib.import_module("brain.empire_%s_integration" % ident)
            info = getattr(mod, "%s_get_info" % ident)()
            self.assertEqual(info["slug"], row["slug"])
            self.assertEqual(info["domain"], row["domain"])
            self.assertTrue(info["ops"])
            demo = getattr(mod, "%s_run" % ident)("demo")
            self.assertIsInstance(demo, dict)
            self.assertTrue(demo.get("ok", True))


class RegistryTests(unittest.TestCase):
    def test_every_seeded_repo_has_a_callable_registry_tool(self):
        tools = er.tools()
        for row in _my_manifest_rows():
            key = "empire_" + er.slug_of(row)
            self.assertIn(key, tools, row["slug"])
            self.assertTrue(callable(tools[key].get("func")), row["slug"])

    def test_a_domain_op_executes_through_the_shared_engine(self):
        ran = 0
        for row in _my_manifest_rows()[:15]:
            ops = [o for o in er.ops_of(row) if o != "demo"]
            if not ops:
                continue
            res = er.run_op(row, ops[0])
            self.assertIsInstance(res, dict)
            ran += 1
        self.assertGreater(ran, 0)

    def test_tool_dispatcher_accepts_an_op(self):
        tools = er.tools()
        row = _my_manifest_rows()[0]
        func = tools["empire_" + er.slug_of(row)]["func"]
        out = func(op="demo")
        self.assertIsInstance(out, dict)


class ToolEntryTests(unittest.TestCase):
    def test_status_tool_reports_honest_numbers(self):
        out = ub.tool_user_batch_650j("status")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"], ub.EXPECTED_COUNT)
        self.assertEqual(out["no_upstream"], 0)
        self.assertEqual(out["domains_used"], len({ub.domain_for(r["num"]) for r in ub.repo_rows()}))

    def test_unresolved_and_missing_actions_are_callable(self):
        for action in ("unresolved", "missing", "sections"):
            out = ub.tool_user_batch_650j(action)
            self.assertTrue(out["ok"], action)


if __name__ == "__main__":
    unittest.main()
