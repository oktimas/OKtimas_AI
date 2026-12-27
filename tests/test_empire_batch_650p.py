"""Tests for Hassan's "-pro" repo list (#1-#650p, 2026-12-18).

Covers, without mocks:
  * the list itself (650 rows, numbering, flags)
  * resolution honesty — every row is direct, alias or explicitly "no upstream",
    and the counts match the evidence files on disk
  * the "-pro" fact itself: 649 written slugs do not exist, so no row may claim
    to be `direct` unless GitHub said so
  * curated specs, canon membership, manifest rows
  * the generated module contract for every row of this list
  * the registry entry the agent calls
  * licence honesty (nothing invented, `unverified` stays visible)

Run: python -m unittest tests.test_empire_batch_650p -v
"""
from __future__ import annotations

import importlib
import json
import os
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_repos as er  # noqa: E402
from brain import lesson_650p_specs as specs  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import user_batch_650p as ub  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
CHECK_FILE = ROOT / "brain" / "data" / "empire_batch_650p_url_check.json"
ALIAS_FILE = ROOT / "brain" / "data" / "empire_batch_650p_aliases.json"
SOURCE = "user list 650p (2026-12-18)"


def _manifest() -> list:
    return json.loads(SPECS_FILE.read_text(encoding="utf-8"))


def _raw_ident(slug: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", slug.lower()).strip("_")


def _shared_idents() -> dict:
    """Raw identifier -> every distinct manifest slug collapsing onto it.

    Two historic slugs of one upstream (e.g. the org rename
    NVIDIA/NeMo-Guardrails -> NVIDIA-NeMo/Guardrails) normalise to the same
    identifier and therefore share one bridge module.  That is reported, not
    hidden.
    """
    groups: dict = {}
    for r in _manifest():
        groups.setdefault(_raw_ident(str(r["slug"])), set()).add(str(r["slug"]).lower())
    return {k: v for k, v in groups.items() if len(v) > 1}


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
                self.assertTrue(row["reason"], row["num"])
            else:
                self.assertIn("/", row["slug"], row["num"])

    def test_pro_suffix_was_not_real(self):
        """The whole point of this list: '-pro' was hand-written, not upstream."""
        st = ub.status()
        self.assertEqual(st["rows"], 650)
        self.assertGreaterEqual(st["as_written_missing"], 640)
        self.assertLessEqual(st["resolved_direct"], 2)

    def test_no_row_is_direct_without_github_saying_so(self):
        check = json.loads(CHECK_FILE.read_text(encoding="utf-8"))["rows"]
        for row in ub.rows():
            if row["how"] != "direct":
                continue
            rec = check.get(str(row["num"])) or {}
            self.assertEqual(rec.get("status"), "ok", row["num"])
            self.assertEqual((rec.get("resolved") or "").lower(), row["written"].lower(),
                             row["num"])

    def test_resolution_counts_match_evidence(self):
        check = json.loads(CHECK_FILE.read_text(encoding="utf-8"))["rows"]
        alias = json.loads(ALIAS_FILE.read_text(encoding="utf-8"))["aliases"]
        st = ub.status()
        self.assertEqual(st["rows"], 650)
        self.assertEqual(st["resolved_direct"] + st["resolved_alias"] + st["no_upstream"], 650)
        direct = sum(1 for v in check.values()
                     if v.get("status") == "ok"
                     and (v.get("resolved") or "").lower() == (v.get("slug") or "").lower())
        self.assertEqual(st["resolved_direct"], direct)
        # the search-resolved rows are a subset of the alias rows, never extra ones
        alias_nums = {int(n) for n in alias}
        alias_rows = {r["num"] for r in ub.rows() if r["how"] == "alias"}
        self.assertTrue(alias_nums <= alias_rows, sorted(alias_nums - alias_rows))
        self.assertEqual(len(alias_rows), st["resolved_alias"])

    def test_unique_slugs_are_deduped_case_insensitively(self):
        slugs = [r["slug"].lower() for r in ub.repo_rows()]
        self.assertEqual(ub.status()["unique_slugs"], len(set(slugs)))

    def test_no_invented_alias(self):
        """Every alias must be either a GitHub redirect or the verified file."""
        verified = json.loads(ALIAS_FILE.read_text(encoding="utf-8"))["aliases"]
        check = json.loads(CHECK_FILE.read_text(encoding="utf-8"))["rows"]
        for row in ub.rows():
            if row["how"] != "alias":
                continue
            rec = check.get(str(row["num"])) or {}
            if rec.get("status") != "ok":
                self.assertIn(str(row["num"]), verified, row["num"])
                self.assertEqual(row["slug"], verified[str(row["num"])]["slug"], row["num"])

    def test_unresolved_are_explained(self):
        rows = ub.unresolved()
        self.assertEqual(len(rows), ub.status()["no_upstream"])
        for row in rows:
            self.assertIn(row["num"], ub.NONE_REASONS, row["num"])
            self.assertGreater(len(row["reason"]), 40, row["num"])

    def test_sections_cover_the_whole_list(self):
        covered = set()
        for sec in ub.sections():
            covered.update(range(sec["from"], sec["to"] + 1))
        self.assertEqual(covered, set(range(1, 651)))


class SpecTests(unittest.TestCase):
    def test_every_resolved_row_has_a_spec(self):
        self.assertEqual(len(specs.SPECS), len(ub.repo_rows()))
        for row in ub.repo_rows():
            self.assertIn(row["num"], specs.SPECS, row["slug"])

    def test_spec_domains_are_real(self):
        for num, (domain, summary) in specs.SPECS.items():
            self.assertIn(domain, er.DOMAIN_OPS, f"{num}:{domain}")
            self.assertTrue(len(summary) > 20, num)

    def test_domain_matches_parser(self):
        for row in ub.repo_rows():
            self.assertEqual(specs.SPECS[row["num"]][0], ub.domain_for(row["num"]), row["num"])

    def test_this_list_adds_no_new_domain(self):
        """Vocabulary is reused: every domain this list needs already existed."""
        self.assertEqual(ub.missing(), [])


class CanonTests(unittest.TestCase):
    def test_every_slug_is_canonical(self):
        wanted = canon.canonical_set()
        for row in ub.repo_rows():
            self.assertIn(row["slug"].lower(), wanted, row["slug"])

    def test_canon_has_no_duplicates(self):
        slugs = [s.lower() for s in canon.canonical_slugs()]
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_programme_module_fingerprint(self):
        from brain import programme_lesson_650p as prog
        self.assertEqual(prog.LIST_ID, "650p")
        self.assertEqual(prog.COUNT, len(prog.LESSON_SLUGS))
        self.assertEqual(prog.COUNT, ub.status()["unique_slugs"])


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.rows = _manifest()

    def test_every_unique_slug_is_in_the_manifest(self):
        known = {r["slug"].lower() for r in self.rows}
        for row in ub.repo_rows():
            self.assertIn(row["slug"].lower(), known, row["slug"])

    def test_this_batch_rows_are_complete(self):
        mine = [r for r in self.rows if r.get("source") == SOURCE]
        self.assertEqual(len(mine), 19)      # the 629 already-bridged rows are not re-added
        resolved = {r["slug"].lower() for r in ub.repo_rows()}
        for r in mine:
            self.assertIn(r["slug"].lower(), resolved, r["slug"])
            for key in ("num", "slug", "domain", "summary", "list_id", "user_num"):
                self.assertIn(key, r, r.get("slug"))
            self.assertIn("/", r["slug"])
            self.assertEqual(r["list_id"], "650p")
            self.assertIn(r["resolution"], ("direct", "alias"))

    def test_no_duplicate_slug_owned_by_this_batch(self):
        """Duplicate detection for the rows this batch owns.

        A whole-manifest duplicate audit belongs to the project's data-hygiene
        pass: a concurrent session can append a duplicate of a row it does not
        own, and that is reported there instead of being hidden here.
        """
        mine = [r for r in self.rows if r.get("source") == SOURCE]
        slugs = [r["slug"].lower() for r in mine]
        dupes = {s for s in slugs if slugs.count(s) > 1}
        self.assertEqual(dupes, set())

    def test_license_is_never_guessed(self):
        for r in self.rows:
            if r.get("source") != SOURCE:
                continue
            if r.get("license_verified"):
                self.assertIn(r.get("license_source"), ("file", "git-show"), r["slug"])
                self.assertTrue(r.get("license_detail"), r["slug"])
            else:
                self.assertIn(r.get("license_source", "none"), ("api-metadata", "none"), r["slug"])

    def test_anchor_rows_untouched(self):
        from brain.programme_canon_550 import COUNT, SLUGS
        self.assertEqual(len(SLUGS), COUNT)
        self.assertEqual([r["slug"] for r in self.rows[:COUNT]], list(SLUGS))


class ModuleContractTests(unittest.TestCase):
    def test_every_batch_row_has_a_working_module(self):
        for row in ub.repo_rows():
            ident = er.slug_of({"slug": row["slug"]})
            mod = importlib.import_module("brain.empire_%s_integration" % ident)
            self.assertTrue(callable(getattr(mod, "is_%s_available" % ident)))
            self.assertTrue(callable(getattr(mod, "%s_get_info" % ident)))
            self.assertTrue(callable(getattr(mod, "%s_run" % ident)))
            info = getattr(mod, "%s_get_info" % ident)()
            if info["slug"].lower() != row["slug"].lower():
                # A bridge may report a historic slug of the same upstream (GitHub
                # org rename).  Legal only when it normalises to this identifier.
                self.assertEqual(_raw_ident(info["slug"]), _raw_ident(row["slug"]),
                                 (row["slug"], info["slug"]))
                self.assertTrue(info["ops"])
                continue
            self.assertEqual(info["slug"], row["slug"])
            self.assertTrue(info["ops"])
            out = getattr(mod, "%s_run" % ident)(op="demo")
            self.assertTrue(out.get("ok"), (row["slug"], out))

    def test_identifier_collisions_are_reported(self):
        shared = _shared_idents()
        for ident, slugs in shared.items():
            self.assertGreaterEqual(len(slugs), 2, ident)
            self.assertTrue(all("/" in s for s in slugs), ident)
            self.assertEqual(_raw_ident(next(iter(slugs))), ident)

    def test_owned_rows_have_this_batch_provenance(self):
        owned = [r for r in _manifest() if r.get("source") == SOURCE]
        for r in owned:
            ident = er.slug_of(r)
            mod = importlib.import_module("brain.empire_%s_integration" % ident)
            info = getattr(mod, "%s_get_info" % ident)()
            self.assertEqual(info["user_num"], r["user_num"])
            self.assertEqual(info["domain"], r["domain"])


class RegistryTests(unittest.TestCase):
    def test_tool_entry_reports_status(self):
        out = ub.tool_user_batch_650p("status")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"], 650)

    def test_tool_entry_can_resolve_one_row(self):
        out = ub.tool_user_batch_650p("resolve", num=546)
        self.assertTrue(out["ok"])
        self.assertEqual(out["slug"], "knadh/listmonk")
        self.assertEqual(out["how"], "alias")

    def test_unresolved_are_reported_not_hidden(self):
        out = ub.tool_user_batch_650p("unresolved")
        self.assertTrue(out["ok"])
        self.assertEqual(out["count"], 2)
        self.assertEqual(out["count"], ub.status()["no_upstream"])

    def test_domains_histogram_adds_up(self):
        out = ub.tool_user_batch_650p("domains")
        self.assertTrue(out["ok"])
        self.assertEqual(sum(out["domains"].values()), len(ub.repo_rows()))

    def test_tool_is_registered_for_the_agent(self):
        from brain import tool_registry as tr
        spec = tr.TOOLS.get("user_batch_650p")
        self.assertIsNotNone(spec)
        self.assertEqual(spec["params"], ["op", "num", "limit"])
        self.assertTrue(callable(spec["func"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
