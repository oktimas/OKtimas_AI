"""Tests for Hassan's ninth repo list (batch 650gk, learning / cloud / stack).

Covers, without mocks:
  * the list itself (650 rows, exact numbering, q flags preserved)
  * resolution honesty — every row is direct, alias or explicitly "no upstream",
    and the counts match the evidence files on disk
  * domain mapping only names domains the registry actually has
  * curated specs and programme canon membership
  * the generated module contract for every seeded repo
  * the two new domains' engines on real inputs
  * registry entry the agent calls
  * licence honesty (`unverified` stays visible, nothing invented)

Run: python -m unittest tests.test_empire_batch_650gk -v
"""
from __future__ import annotations

import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_impl_lesson_650gk as impl  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import user_batch_650gk as ub  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"
SPECS_FILE = DATA / "empire_specs.json"
NEW_DOMAINS = ("learning-corpus", "cloud-sdk")


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class ListTests(unittest.TestCase):
    def test_list_is_exact(self):
        rows = ub.rows()
        self.assertEqual(len(rows), 650)
        self.assertEqual([r["num"] for r in rows], list(range(1, 651)))

    def test_flags_are_known_and_q_is_kept(self):
        rows = ub.rows()
        allowed = ("", "q", "x", "qx")      # qx = user said "check karo" AND no upstream
        for row in rows:
            self.assertIn(row["flag"], allowed, row["num"])
        self.assertGreater(sum(1 for r in rows if "q" in r["flag"]), 400)
        self.assertGreater(sum(1 for r in rows if "x" in r["flag"]), 100)

    def test_every_row_resolves_to_one_of_three_states(self):
        for row in ub.rows():
            self.assertIn(row["how"], ("direct", "alias", "none"), row["num"])
            if row["how"] == "none":
                self.assertEqual(row["slug"], "", row["num"])
                self.assertTrue(row.get("reason"), row["num"])
            else:
                self.assertIn("/", row["slug"], row["num"])

    def test_counts_match_evidence_files(self):
        check = _json(DATA / "empire_batch_650gk_url_check.json")["rows"]
        aliases = _json(DATA / "empire_batch_650gk_aliases.json")["rows"]
        st = ub.status()
        direct = sum(1 for v in aliases.values() if v.get("how") == "direct")
        alias = sum(1 for v in aliases.values()
                    if v.get("slug") and v.get("how") not in ("none", "direct"))
        self.assertEqual(st["rows"], 650)
        self.assertEqual(st["resolved_direct"], direct)
        self.assertEqual(st["resolved_alias"], alias)
        self.assertEqual(st["resolved_direct"] + st["resolved_alias"] + st["no_upstream"], 650)
        # every 'ok' row from the API must have ended up direct or alias
        ok = sum(1 for v in check.values() if v.get("status") == "ok")
        self.assertGreaterEqual(direct + alias, ok)

    def test_no_invented_alias(self):
        aliases = _json(DATA / "empire_batch_650gk_aliases.json")["rows"]
        for row in ub.rows():
            if row["how"] == "alias":
                entry = aliases[str(row["num"])]
                self.assertEqual(row["slug"], entry["slug"])
                self.assertTrue(entry.get("evidence"))

    def test_sections_cover_every_row_once(self):
        covered = []
        for sec in ub.sections():
            covered.extend(range(sec["from"], sec["to"] + 1))
        self.assertEqual(sorted(covered), list(range(1, 651)))


class DomainTests(unittest.TestCase):
    def test_every_domain_exists_in_registry(self):
        for num in range(1, 651):
            self.assertIn(ub.domain_for(num), er.DOMAIN_OPS, num)

    def test_new_domains_have_the_declared_ops(self):
        for domain in NEW_DOMAINS:
            self.assertIn(domain, er.DOMAIN_OPS)
            self.assertGreaterEqual(len(er.DOMAIN_OPS[domain]), 4)

    def test_new_engines_return_structured_output(self):
        res = impl.curriculum_map(tracks="core", modules="6")
        self.assertIsInstance(res, dict)
        self.assertIn("op", res)
        res = impl.sdk_plan(services="s3,glue", language="python")
        self.assertIsInstance(res, dict)
        res = impl.quota_budget(count=1000, size=10, budget=50)
        self.assertIsInstance(res, dict)


class SpecsTests(unittest.TestCase):
    def test_specs_cover_resolved_rows_only(self):
        try:
            from brain import lesson_650gk_specs as specs
        except ImportError:  # batch not built yet
            self.skipTest("lesson_650gk_specs not generated yet")
        resolved = {r["num"] for r in ub.repo_rows()}
        self.assertEqual(set(specs.SPECS), resolved)
        for num, (domain, summary) in specs.SPECS.items():
            self.assertEqual(domain, ub.domain_for(num), num)
            self.assertGreater(len(summary), 30, num)

    def test_canon_contains_every_resolved_slug(self):
        try:
            from brain import programme_lesson_650gk as prog
        except ImportError:
            self.skipTest("programme_lesson_650gk not generated yet")
        wanted = canon.canonical_set()
        for slug in prog.LESSON_SLUGS:
            self.assertIn(slug.lower(), wanted)


class ManifestTests(unittest.TestCase):
    def test_seeded_rows_are_unique_and_numbered(self):
        manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
        mine = [r for r in manifest if r.get("list_id") == ub.LIST_ID]
        slugs = [str(r["slug"]).lower() for r in mine]
        self.assertEqual(len(slugs), len(set(slugs)), "duplicate slug in this batch")
        nums = [int(r.get("num") or 0) for r in manifest]
        self.assertEqual(len(nums), len(set(nums)), "duplicate manifest num")

    def test_unresolved_rows_are_not_seeded(self):
        manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
        seeded = {str(r.get("slug")).lower() for r in manifest if isinstance(r, dict)}
        for row in ub.unresolved():
            self.assertEqual(row["slug"], "")
            self.assertNotIn("", seeded)

    def test_licence_never_invented(self):
        manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
        for r in manifest:
            if r.get("list_id") != ub.LIST_ID:
                continue
            if not r.get("license_verified"):
                self.assertIn(str(r.get("license")).lower(),
                              ("unverified", "noassertion", "other", ""), r["slug"])


class ModuleContractTests(unittest.TestCase):
    def test_every_seeded_row_has_a_module(self):
        manifest = json.loads(SPECS_FILE.read_text(encoding="utf-8"))
        mine = [r for r in manifest if r.get("list_id") == ub.LIST_ID]
        if not mine:
            self.skipTest("batch not seeded yet")
        checked = 0
        for r in mine:
            ident = canon.module_name(r["slug"])
            mod_name = f"empire_{ident}_integration"
            try:
                mod = __import__(f"brain.{mod_name}", fromlist=["INFO"])
            except Exception as exc:  # noqa: BLE001
                self.fail(f"{r['slug']}: module {mod_name} import failed: {exc}")
            info = mod.INFO
            self.assertEqual(info["slug"], r["slug"])
            if info.get("list_id") and info["list_id"] != ub.LIST_ID:
                # A module generated by an earlier batch for the same slug is
                # reused, not duplicated — that earlier row must exist.  Modules
                # rebuilt by the central generator carry no list_id field.
                prior = [x for x in manifest
                         if x.get("slug") == r["slug"] and x.get("list_id") == info["list_id"]]
                self.assertTrue(prior, f"{r['slug']}: shared module without its earlier row")
            for fn in (f"is_{mod.SLUG_ID}_available", f"{mod.SLUG_ID}_get_info"):
                self.assertTrue(hasattr(mod, fn), f"{r['slug']} missing {fn}")
            checked += 1
        self.assertGreater(checked, 0)


class RegistryTests(unittest.TestCase):
    def test_tool_entry(self):
        out = ub.tool_user_batch_650gk("status")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"], 650)
        sec = ub.tool_user_batch_650gk("sections")
        self.assertTrue(sec["ok"])
        self.assertGreater(len(sec["sections"]), 20)


if __name__ == "__main__":
    unittest.main()
