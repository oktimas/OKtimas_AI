# -*- coding: utf-8 -*-
"""Tests for Hassan's list #500d20 (500 rows, pasted 2026-12-19, verified 2026-12-20).

Covers, without mocks:
  * the list itself (500 rows, numbering, exact order, no missing repos)
  * live GitHub evidence + licence honesty (nothing invented)
  * curated specs (domain + real summary for every row)
  * canon + manifest membership and canonical order
  * the generated module contract for every new repo
  * the registry entries the agent calls (empire_* + trackers)
  * clone ledger consistency when present (no false "cloned" claims)

Run: python -m unittest tests.test_empire_batch_500d20 -v
"""
from __future__ import annotations

import importlib
import inspect
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_repos as er  # noqa: E402
from brain import lesson_500d20_specs as specs  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import user_batch_500d20 as ub  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANCHOR_COUNT = 550
LIST_ID = ub.LIST_ID


class ListTests(unittest.TestCase):
    def test_list_is_exact(self):
        rows = ub.rows()
        self.assertEqual(len(rows), 500)
        self.assertEqual([r["num"] for r in rows], list(range(1, 501)))
        self.assertEqual(ub.validate(), [])

    def test_every_row_is_a_repo(self):
        self.assertEqual(len(ub.repo_rows()), 500)
        for row in ub.rows():
            self.assertIn("/", row["slug"], row["num"])
            self.assertTrue(row["url"].startswith("https://github.com/"), row["num"])
            self.assertTrue(row["slug_lower"] == row["slug"].lower(), row["num"])

    def test_no_duplicate_repo_slugs(self):
        slugs = [r["slug_lower"] for r in ub.repo_rows()]
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_github_evidence_for_every_row(self):
        path = Path(ROOT) / "brain" / "data" / "empire_lesson_500d20_resolution.json"
        self.assertTrue(path.exists())
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(len(data), 500)
        for row in data:
            self.assertIn(row.get("status"), ("verified", "mapped", "missing"))
            if row.get("status") != "missing":
                self.assertTrue(row.get("resolved"), row.get("num"))
                self.assertTrue(row.get("meta", {}).get("full_name"), row.get("num"))

    def test_raw_urls_preserved(self):
        raw = Path(ROOT) / "data" / "galaxy_w2" / "urls.txt"
        self.assertTrue(raw.exists())
        self.assertEqual(len([l for l in raw.read_text(encoding="utf-8").splitlines() if l.strip()]), 500)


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

    def test_classification_covers_many_domains(self):
        self.assertGreaterEqual(specs.status()["domains"], 60)


class CanonManifestTests(unittest.TestCase):
    def test_anchor_rows_untouched(self):
        from brain.programme_canon_550 import SLUGS as ANCHOR
        rows = er.specs()
        self.assertEqual([s["slug"].lower() for s in rows[:ANCHOR_COUNT]],
                         [s.lower() for s in ANCHOR])

    def test_every_list_repo_is_requested_and_seeded(self):
        wanted = canon.canonical_set()
        seeded = {s["slug"].lower() for s in er.specs()}
        for row in ub.repo_rows():
            self.assertIn(row["slug_lower"], wanted)
            self.assertIn(row["slug_lower"], seeded)

    def test_batch_rows_keep_canonical_order(self):
        rows = er.specs()
        index = {s.lower(): i for i, s in enumerate(canon.canonical_slugs())}
        mine = [r for r in rows if str(r.get("list_id", "")) == LIST_ID]
        positions = [index[str(r["slug"]).lower()] for r in mine if str(r["slug"]).lower() in index]
        self.assertEqual(len(positions), len(mine), "batch row missing from canon")
        self.assertEqual(positions, sorted(positions), "batch rows out of canonical order")

    def test_owned_earlier_rows_not_reintegrated(self):
        rows = er.specs()
        by_slug = {str(r["slug"]).lower(): r for r in rows}
        report = ub.overlap_report()
        owned = [r for r in report if r["state"].startswith("owned-earlier")]
        self.assertGreaterEqual(len(owned), 20)
        for row in owned:
            mrow = by_slug[row["slug_lower"]]
            self.assertNotEqual(str(mrow.get("list_id", "")), LIST_ID, row["slug"])
        seeded = [r for r in rows if str(r.get("list_id", "")) == LIST_ID]
        self.assertEqual(len(seeded), 500 - len(owned))

    def test_numbers_unique_and_slugs_unique(self):
        rows = er.specs()
        slugs = [str(r["slug"]).lower() for r in rows]
        self.assertEqual(len(slugs), len(set(slugs)))
        nums = [int(r["num"]) for r in rows]
        self.assertEqual(len(nums), len(set(nums)))


class ModuleContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seeded = [r for r in er.specs() if str(r.get("list_id", "")) == LIST_ID]

    def test_every_new_repo_has_a_native_module(self):
        from brain.empire_repos import slug_of
        self.assertGreaterEqual(len(self.seeded), 450)
        for spec in self.seeded:
            ident = slug_of(spec)
            mod = importlib.import_module("brain.empire_" + ident + "_integration")
            for suffix in ("is_%s_available", "%s_get_info", "%s_run"):
                self.assertTrue(callable(getattr(mod, suffix % ident)), (spec["slug"], suffix))
            self.assertTrue(getattr(mod, "is_%s_available" % ident)())
            info = getattr(mod, "%s_get_info" % ident)()
            self.assertEqual(er.slug_of(info), ident, spec["slug"])
            self.assertEqual(info["slug"], spec["slug"])
            self.assertIn(info["domain"], er.DOMAIN_OPS)

    def test_demo_runs_on_every_new_repo(self):
        from brain.empire_repos import run_op
        for spec in self.seeded:
            out = run_op(spec, "demo")
            self.assertTrue(out.get("ok"), (spec["slug"], out))
            self.assertEqual(out.get("slug"), spec["slug"])


class RegistryTests(unittest.TestCase):
    def test_every_list_repo_has_a_tool(self):
        from brain.empire_repos import slug_of
        tools = er.tools()
        for spec in er.specs():
            if str(spec.get("list_id", "")) == LIST_ID:
                self.assertIn("empire_" + slug_of(spec), tools)

    def test_tool_registry_contains_our_tools(self):
        from brain.tool_registry import TOOLS
        from brain.empire_repos import slug_of
        mine = [s for s in er.specs() if str(s.get("list_id", "")) == LIST_ID]
        self.assertGreaterEqual(len(mine), 450)
        missing = [s["slug"] for s in mine if ("empire_" + slug_of(s)) not in TOOLS]
        self.assertEqual(missing, [])

    def test_tracker_tool(self):
        out = ub.tool_user_batch_500d20("status")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"], 500)
        self.assertGreater(len(ub.tool_user_batch_500d20("sections")["sections"]), 60)


class LicenceHonestyTests(unittest.TestCase):
    def test_licence_file_never_claims_verified_for_unknown(self):
        path = Path(ROOT) / "brain" / "data" / "empire_lesson_500d20_licenses.json"
        self.assertTrue(path.exists())
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(len(data), 500)
        for row in data:
            if row.get("license") in ("unverified", "NOASSERTION", "NOT-FOUND", "RATE-LIMITED"):
                self.assertFalse(row.get("verified"), row.get("slug"))

    def test_seeded_rows_have_a_licence_string(self):
        for row in er.specs():
            if str(row.get("list_id", "")) == LIST_ID:
                self.assertTrue(str(row.get("license", "")).strip(), row.get("slug"))
                self.assertNotIn(str(row.get("license")), ("NOT-FOUND", "RATE-LIMITED"))


class CloneLedgerTests(unittest.TestCase):
    def test_clone_ledger_is_consistent_when_present(self):
        path = Path(ROOT) / "brain" / "data" / "empire_batch_500d20_clones.json"
        if not path.exists():
            self.skipTest("clone ledger not written yet")
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertIn("repos", data)
        for row in data.get("repos", []):
            self.assertIn(row.get("status"), ("cloned", "failed", "timeout", "error"), row.get("slug"))
            if row.get("status") == "cloned":
                self.assertTrue(row.get("dest"), row.get("slug"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
