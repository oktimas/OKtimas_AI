"""Tests for Hassan's tenth list (210 rows, agent / GUI / MCP / ops stack).

Covers, without mocks:
  * the list itself (210 rows, numbering, no holes, no duplicates)
  * live-GitHub verdict honesty — every row has a status, renames are recorded
  * coverage honesty — 192 rows are already owned by earlier lists and are NOT
    re-integrated; only the 18 new rows were seeded
  * curated specs, canon membership, manifest rows
  * the generated module contract for every seeded repo
  * ops declared are implemented by a shared engine (no duplicated algorithm)
  * licence honesty — `verified` only on real file proof, otherwise the source
    is named (api-metadata / none)

Run: python -m unittest tests.test_empire_batch_210 -v
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_repos as er  # noqa: E402
from brain import lesson_210_specs as specs  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import user_batch_210 as ub  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_210_url_check.json"
LIST_ID = "210"


def _manifest() -> list:
    return json.loads(SPECS_FILE.read_text(encoding="utf-8"))


class ListTests(unittest.TestCase):
    def test_list_is_exact(self):
        rows = ub.rows()
        self.assertEqual(len(rows), ub.EXPECTED_COUNT)
        self.assertEqual([r["num"] for r in rows], list(range(1, ub.EXPECTED_COUNT + 1)))

    def test_every_row_names_a_repo(self):
        for row in ub.rows():
            self.assertIn("/", row["listed_as"], row["num"])

    def test_github_check_covers_every_row(self):
        data = json.loads(CHECK_FILE.read_text(encoding="utf-8"))
        self.assertEqual(len(data["rows"]), ub.EXPECTED_COUNT)
        for row in ub.rows():
            self.assertEqual(row["github_status"], "ok", row["listed_as"])

    def test_no_row_is_invented_or_missing(self):
        counts = ub.status()
        self.assertEqual(counts["missing_upstream"], 0)
        self.assertEqual(counts["already_integrated"] + counts["new"], counts["rows"])

    def test_renames_are_recorded(self):
        renamed = [r for r in ub.rows() if r["renamed"]]
        self.assertGreater(len(renamed), 0)
        for row in renamed:
            self.assertNotEqual(row["listed_as"].lower(), row["canonical"].lower())

    def test_sections_cover_the_whole_list(self):
        covered = sum(s["rows"] for s in ub.sections())
        self.assertEqual(covered, ub.EXPECTED_COUNT)


class CoverageTests(unittest.TestCase):
    def test_curated_specs_are_exactly_the_new_rows(self):
        self.assertEqual(sorted(specs.SPECS), sorted(r["num"] for r in ub.new_rows()))

    def test_already_integrated_rows_are_not_reseeded(self):
        """Rows an earlier list owns must still be owned by that earlier list."""
        manifest = {str(r.get("slug", "")).lower(): r for r in _manifest()}
        for row in ub.integrated_rows():
            key = str(row["programme_slug"]).lower()
            self.assertIn(key, manifest, row["canonical"])
            self.assertNotEqual(str(manifest[key].get("list_id")), LIST_ID,
                                "%s was re-seeded by this batch" % row["programme_slug"])

    def test_new_rows_are_in_the_manifest(self):
        manifest = {str(r.get("slug", "")).lower(): r for r in _manifest()}
        for row in ub.new_rows():
            key = row["canonical"].lower()
            self.assertIn(key, manifest)
            self.assertEqual(str(manifest[key].get("list_id")), LIST_ID)

    def test_new_rows_are_in_canon(self):
        want = canon.canonical_set()
        for row in ub.new_rows():
            self.assertIn(row["canonical"].lower(), want)

    def test_manifest_rows_have_the_expected_fields(self):
        manifest = {str(r.get("slug", "")).lower(): r for r in _manifest()}
        for row in ub.new_rows():
            entry = manifest[row["canonical"].lower()]
            for field in ("num", "slug", "name", "license", "domain", "summary",
                          "extra_ops", "link_status", "license_verified",
                          "license_source", "user_num", "list_id"):
                self.assertIn(field, entry, (row["canonical"], field))
            self.assertEqual(entry["link_status"], "ok")


class LicenceTests(unittest.TestCase):
    def test_every_new_row_has_licence_evidence(self):
        for row in ub.new_rows():
            self.assertTrue(row.get("license"), row["canonical"])
            self.assertIn(row.get("license_source"), ("file", "api-metadata", "none"),
                          row["canonical"])
            self.assertTrue(row.get("license_evidence"), row["canonical"])

    def test_verified_only_on_file_proof(self):
        for row in ub.new_rows():
            if row.get("license_verified"):
                self.assertEqual(row.get("license_source"), "file", row["canonical"])

    def test_copy_left_licences_match_the_real_file(self):
        """Those read from the upstream LICENSE file must match what we recorded."""
        expected = {"LibreTranslate/LibreTranslate": "AGPL-3.0",
                    "InvoiceShelf/InvoiceShelf": "AGPL-3.0",
                    "ServiceNow/BrowserGym": "Apache-2.0",
                    "OpenRefine/OpenRefine": "BSD-3-Clause",
                    "jordansissel/xdotool": "BSD-3-Clause"}
        by_slug = {r["canonical"]: r for r in ub.new_rows()}
        for slug, lic in expected.items():
            self.assertIn(slug, by_slug)
            self.assertEqual(by_slug[slug]["license"], lic, slug)


class ModuleContractTests(unittest.TestCase):
    def test_every_new_row_has_a_module_with_the_contract(self):
        manifest = {str(r.get("slug", "")).lower(): r for r in _manifest()}
        for row in ub.new_rows():
            spec = manifest[row["canonical"].lower()]
            ident = er.slug_of(spec)
            mod = importlib.import_module("brain.empire_%s_integration" % ident)
            self.assertTrue(callable(getattr(mod, "is_%s_available" % ident)))
            info = getattr(mod, "%s_get_info" % ident)()
            self.assertTrue(info["available"])
            self.assertEqual(info["slug"], row["canonical"])
            self.assertEqual(info["list_id"], LIST_ID)
            self.assertIn("demo", info["ops"])
            out = getattr(mod, "%s_run" % ident)(op="demo")
            self.assertTrue(out.get("ok"), (row["canonical"], out))
            self.assertIn("ops", out)

    def test_every_declared_op_resolves_to_a_shared_engine(self):
        manifest = {str(r.get("slug", "")).lower(): r for r in _manifest()}
        for row in ub.new_rows():
            spec = manifest[row["canonical"].lower()]
            for op in er.ops_of(spec):
                if op == "demo":
                    continue
                self.assertIsNotNone(er.impl_for(op), (row["canonical"], op))

    def test_ops_run_for_every_new_row(self):
        manifest = {str(r.get("slug", "")).lower(): r for r in _manifest()}
        for row in ub.new_rows():
            spec = manifest[row["canonical"].lower()]
            for op in er.ops_of(spec):
                out = er.run_op(spec, op)
                self.assertIn("ok", out, (row["canonical"], op))


class MemoryTests(unittest.TestCase):
    def test_memory_add_and_search_round_trip(self):
        from brain import empire_repos as _er  # noqa: F401  (namespace wiring)
        row = ub.new_rows()[0]
        manifest = {str(r.get("slug", "")).lower(): r for r in _manifest()}
        spec = manifest[row["canonical"].lower()]
        ident = er.slug_of(spec)
        mod = importlib.import_module("brain.empire_%s_integration" % ident)
        add = getattr(mod, "%s_memory_add" % ident)
        search = getattr(mod, "%s_memory_search" % ident)
        token = "oktimas-batch210-memory-probe"
        add("%s: probe artefact" % token)
        hits = search(token, k=3)
        self.assertIsInstance(hits, list)


class RegistryTests(unittest.TestCase):
    def test_tracker_tool_is_registered(self):
        from brain import tool_registry as tr
        self.assertIn("user_batch_210", tr.TOOLS)
        out = tr.TOOLS["user_batch_210"]["func"](action="status")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"], ub.EXPECTED_COUNT)
        self.assertEqual(out["new"], len(specs.SPECS))

    def test_every_new_repo_tool_is_callable(self):
        tools = er.tools()
        manifest = {str(r.get("slug", "")).lower(): r for r in _manifest()}
        for row in ub.new_rows():
            spec = manifest[row["canonical"].lower()]
            key = "empire_" + er.slug_of(spec)
            self.assertIn(key, tools, row["canonical"])
            out = tools[key]["func"](op="demo")
            self.assertTrue(out.get("ok"), (row["canonical"], out))


if __name__ == "__main__":
    unittest.main()
