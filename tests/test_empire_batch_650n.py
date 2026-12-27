"""Tests for Hassan's 650n repo list (#1-#500, 2026-12-19 — agents/skills/MCP).

Covers, without mocks:
  * the list itself (500 rows, numbering, flags)
  * resolution honesty — every row is direct, alias or explicitly "no upstream",
    and the counts match the evidence files on disk
  * curated specs, canon membership, manifest rows
  * the generated module contract for every seeded repo
  * the new `agent-skills` domain engine on real inputs (including negative cases)
  * the registry entry the agent calls
  * licence honesty (nothing invented, `unverified` stays visible)

Run: python -m unittest tests.test_empire_batch_650n -v
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_impl_lesson_650n as impl  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import lesson_650n_specs as specs  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import user_batch_650n as ub  # noqa: E402
from brain.empire_domains_lesson_650n import OP_TITLE  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_650n_url_check.json"
MANUAL_FILE = ROOT / "brain" / "data" / "empire_batch_650n_manual.json"
NEW_DOMAINS = ("agent-skills",)


def _manifest() -> list:
    return json.loads(SPECS_FILE.read_text(encoding="utf-8"))


class ListTests(unittest.TestCase):
    def test_list_is_exact(self):
        rows = ub.rows()
        self.assertEqual(len(rows), 500)
        self.assertEqual([r["num"] for r in rows], list(range(1, 501)))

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
        check = json.loads(CHECK_FILE.read_text(encoding="utf-8"))["rows"]
        manual = json.loads(MANUAL_FILE.read_text(encoding="utf-8"))["rows"]
        rejected = [v for v in manual.values() if not v.get("slug")]
        st = ub.status()
        self.assertEqual(st["rows"], 500)
        self.assertEqual(st["resolved_direct"],
                         sum(1 for v in check.values() if v.get("status") == "ok"))
        self.assertEqual(st["no_upstream"], len(rejected))
        self.assertEqual(st["resolved_direct"] + st["resolved_alias"] + st["no_upstream"], 500)

    def test_unique_slugs_are_deduped_case_insensitively(self):
        slugs = [r["slug"].lower() for r in ub.repo_rows()]
        self.assertEqual(ub.status()["unique_slugs"], len(set(slugs)))

    def test_no_invented_alias(self):
        """Every alias must be in the hand-verified manual file with the same slug."""
        manual = json.loads(MANUAL_FILE.read_text(encoding="utf-8"))["rows"]
        for row in ub.rows():
            if row["how"] == "alias":
                self.assertIn(str(row["num"]), manual, row["num"])
                self.assertEqual(row["slug"], manual[str(row["num"])]["slug"], row["num"])

    def test_unresolved_rows_name_a_reason(self):
        manual = json.loads(MANUAL_FILE.read_text(encoding="utf-8"))["rows"]
        for row in ub.unresolved():
            entry = manual.get(str(row["num"]))
            self.assertIsNotNone(entry, row["num"])
            self.assertFalse(entry.get("slug"), row["num"])
            self.assertTrue(entry.get("reason"), row["num"])

    def test_sections_cover_the_whole_list(self):
        covered = set()
        for sec in ub.sections():
            covered.update(range(sec["from"], sec["to"] + 1))
        self.assertEqual(covered, set(range(1, 501)))

    def test_every_section_domain_is_registered(self):
        for sec in ub.sections():
            self.assertIn(sec["domain"], er.DOMAIN_OPS, sec["domain"])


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
        slugs = [s.lower() for s in canon.canonical_slugs()]
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_generated_canon_module_matches_the_parser(self):
        from brain import programme_lesson_650n as lesson
        expected = []
        seen = set()
        for row in ub.repo_rows():
            key = row["slug"].lower()
            if key in seen:
                continue
            seen.add(key)
            expected.append(row["slug"])
        self.assertEqual(list(lesson.LESSON_SLUGS), expected)
        self.assertEqual(lesson.COUNT, len(expected))


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.rows = _manifest()

    def test_every_unique_slug_is_in_the_manifest(self):
        known = {r["slug"].lower() for r in self.rows}
        for row in ub.repo_rows():
            self.assertIn(row["slug"].lower(), known, row["slug"])

    def test_this_batch_rows_are_complete(self):
        mine = [r for r in self.rows if r.get("list_id") == "650n"]
        self.assertGreater(len(mine), 400)
        resolved = {r["slug"].lower() for r in ub.repo_rows()}
        for r in mine:
            self.assertIn(r["slug"].lower(), resolved, r["slug"])
            for key in ("num", "slug", "domain", "summary", "list_id", "user_num"):
                self.assertIn(key, r, r.get("slug"))
            self.assertIn("/", r["slug"])
            self.assertEqual(r["source"], "user list 650n (2026-12-19)")

    def test_no_duplicate_slug_in_manifest(self):
        slugs = [r["slug"].lower() for r in self.rows]
        dupes = {s for s in slugs if slugs.count(s) > 1}
        self.assertEqual(dupes, set())

    def test_license_is_never_guessed(self):
        for r in self.rows:
            if r.get("list_id") != "650n":
                continue
            if r.get("license_verified"):
                self.assertIn(r.get("license_source"), ("file", "git-show", "api"),
                              r["slug"])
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
        rows = [r for r in _manifest() if r.get("list_id") == "650n"]
        self.assertGreater(len(rows), 400)
        for r in rows:
            slug_id = er.slug_of(r)
            mod = importlib.import_module("brain.empire_%s_integration" % slug_id)
            self.assertTrue(callable(getattr(mod, "is_%s_available" % slug_id)))
            self.assertTrue(callable(getattr(mod, "%s_get_info" % slug_id)))
            self.assertTrue(callable(getattr(mod, "%s_run" % slug_id)))
            info = getattr(mod, "%s_get_info" % slug_id)()
            self.assertEqual(info["slug"], r["slug"])
            self.assertTrue(info["ops"])
            out = getattr(mod, "%s_run" % slug_id)(op="demo")
            self.assertTrue(out.get("ok"), out)

    def test_ops_declared_are_implemented(self):
        for r in _manifest():
            if r.get("list_id") != "650n":
                continue
            for op in er.ops_of(r):
                if op == "demo":          # demo is served by run_op itself
                    continue
                self.assertIsNotNone(er.impl_for(op), f"{r['slug']}:{op}")

    def test_every_module_file_exists(self):
        for r in _manifest():
            if r.get("list_id") != "650n":
                continue
            path = ROOT / "brain" / ("empire_%s_integration.py" % er.slug_of(r))
            self.assertTrue(path.exists(), r["slug"])


class NewDomainTests(unittest.TestCase):
    def test_new_domains_registered(self):
        for d in NEW_DOMAINS:
            self.assertIn(d, er.DOMAIN_OPS, d)
            self.assertGreaterEqual(len(er.DOMAIN_OPS[d]), 4, d)

    def test_impl_exposes_every_new_op(self):
        for op in OP_TITLE:
            self.assertTrue(callable(getattr(impl, op, None)), op)

    def test_ops_run_on_real_inputs(self):
        cases = [
            ("skill_plan", {"goal": "a SKILL.md that reviews pull requests"}),
            ("skill_token_budget", {"count": 12, "size": 4}),
            ("skill_matrix", {"query": "skill vs capability matrix"}),
        ]
        for op, kw in cases:
            out = getattr(impl, op)(**kw)
            self.assertIsInstance(out, dict, op)
            self.assertIn("op", out, op)

    def test_check_op_flags_missing_items(self):
        """A manifest check must fail on incomplete data, not always pass."""
        bad = impl.skill_manifest_check(data="name: my-skill\nno frontmatter here")
        self.assertEqual(bad["verdict"], "needs-fix", bad)
        self.assertTrue(bad["issues"], bad)
        good = impl.skill_manifest_check(
            data="name: my-skill\nDescription: does a job\ntriggers: when asked\n"
                 "allowed tools: read, write\nlicense attribution: MIT")
        self.assertEqual(good["verdict"], "pass", good)

    def test_check_op_without_data_asks_for_input(self):
        out = impl.skill_manifest_check()
        self.assertEqual(out["verdict"], "manual-review", out)
        self.assertTrue(out["checklist"], out)


class RegistryTests(unittest.TestCase):
    def test_tool_entry_reports_status(self):
        out = ub.tool_user_batch_650n("status")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"], 500)

    def test_tool_entry_can_resolve_one_row(self):
        out = ub.tool_user_batch_650n("resolve", num=1)
        self.assertTrue(out["ok"])
        self.assertEqual(out["slug"], "zhaoyingjun/chatbot")
        self.assertEqual(out["how"], "direct")

    def test_unresolved_are_reported_not_hidden(self):
        out = ub.tool_user_batch_650n("unresolved")
        self.assertTrue(out["ok"])
        self.assertGreater(out["count"], 0)
        self.assertEqual(out["count"], ub.status()["no_upstream"])

    def test_registry_exposes_batch_tool(self):
        from brain.tool_registry import TOOLS
        self.assertIn("user_batch_650n", TOOLS)
        self.assertTrue(callable(TOOLS["user_batch_650n"]["func"]))

    def test_every_batch_repo_is_a_callable_tool(self):
        tools = er.tools()
        rows = [r for r in _manifest() if r.get("list_id") == "650n"]
        for r in rows:
            key = "empire_" + er.slug_of(r)
            self.assertIn(key, tools, r["slug"])
            self.assertTrue(callable(tools[key]["func"]), r["slug"])


class ProbeTests(unittest.TestCase):
    def test_probe_can_report_a_650n_repo(self):
        from brain import empire_probe as ep
        out = ep.probe("zhaoyingjun/chatbot", check_runtime=False)
        self.assertTrue(out["ok"])
        self.assertTrue(out["tiers"]["registry"])

    def test_probe_rejects_unknown_slug(self):
        from brain import empire_probe as ep
        out = ep.probe("nobody/not-a-repo")
        self.assertFalse(out["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
