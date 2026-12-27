"""Tests for Hassan's tenth list (650e) — verification-first integration contract.

Companion to tests/test_empire_batch_650e.py (which covers the full batch).  The
point of this file is the VERIFICATION CONTRACT, not the volume:
  * the list file parses to exactly 650 rows, numbers 1..650, no duplicate slugs
  * every row has a live GitHub check recorded (48 exist as written, 602 404)
  * every row that resolves to an upstream repo is integrated (manifest row +
    working module + registry tool)
  * a row with no provable upstream carries no slug — nothing is invented

Rebuilt 2026-12-18 against the strict resolution API (rows()/repo_rows()/status);
the old audit-file API it used earlier was removed when the strict pass replaced
the 338 loose aliases with 7 strict same-owner matches.

Run: python -m unittest tests.test_batch_650e
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_repos as er  # noqa: E402
from brain import tool_registry  # noqa: E402
from brain import user_batch_650e as ub  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK_FILE = os.path.join(ROOT, "brain", "data", "empire_batch_650e_url_check.json")


def _manifest() -> list:
    path = os.path.join(ROOT, "brain", "data", "empire_specs.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _check_rows() -> dict:
    with open(CHECK_FILE, encoding="utf-8") as fh:
        return json.load(fh)["rows"]


class ListTests(unittest.TestCase):
    def test_list_is_complete(self):
        rows = ub.rows()
        self.assertEqual(len(rows), 650)
        self.assertEqual([r["num"] for r in rows], list(range(1, 651)))

    def test_listed_slugs_are_unique(self):
        slugs = [r["listed"].lower() for r in ub.rows()]
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_gate_is_green(self):
        self.assertEqual(ub.status()["gate"], "GREEN")


class VerificationTests(unittest.TestCase):
    def test_every_row_was_checked(self):
        data = _check_rows()
        self.assertEqual(len(data), 650, "every row must carry a GitHub check")
        for num, row in data.items():
            self.assertIn(row.get("status"), ("ok", "not-found"), num)

    def test_direct_rows_exist_on_github(self):
        checks = _check_rows()
        direct = [r for r in ub.rows() if r["how"] == "direct"]
        self.assertEqual(len(direct), 48)
        for row in direct:
            chk = checks.get(str(row["num"]), {})
            self.assertEqual(chk.get("status"), "ok", row["listed"])

    def test_unresolved_rows_have_no_invented_slug(self):
        for row in ub.rows():
            if row["how"] == "none":
                self.assertEqual(row["slug"], "", row["num"])
                self.assertTrue(row.get("reason"), row["num"])

    def test_resolved_rows_are_real_upstreams(self):
        checks = _check_rows()
        for row in ub.repo_rows():
            self.assertIn("/", row["slug"], row["num"])
            self.assertIn(row["how"], ("direct", "alias"), row["num"])
            if row["how"] == "direct":
                self.assertEqual(checks.get(str(row["num"]), {}).get("status"), "ok")


class IntegrationTests(unittest.TestCase):
    def test_every_resolved_repo_is_integrated(self):
        have = {str(r.get("slug", "")).lower() for r in _manifest()}
        missing = [r["slug"] for r in ub.repo_rows()
                   if r["slug"].lower() not in have]
        self.assertEqual(missing, [], "resolved but not integrated: %s" % missing)

    def test_our_resolved_repos_have_modules_and_tools(self):
        rows = _manifest()
        by_slug = {str(r.get("slug", "")).lower(): r for r in rows}
        tools = tool_registry.TOOLS
        for r in ub.repo_rows():
            row = by_slug[r["slug"].lower()]
            ident = er.slug_of(row)
            module = importlib.import_module(er.module_of(row))
            out = getattr(module, "%s_run" % ident)(op="demo")
            self.assertIsInstance(out, dict, r["slug"])
            self.assertTrue(out.get("ok", True), "%s demo failed" % r["slug"])
            self.assertIn("empire_" + ident, tools, r["slug"])


if __name__ == "__main__":
    unittest.main()
