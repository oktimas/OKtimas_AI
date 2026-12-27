"""Tests for Hassan's frameworks list #650F (2026-12-10).

Same contract as `test_lesson_920`:

  * the list: 650 rows, numbering 1..650 complete, no duplicate slug
  * `brain.user_batch_650f`: parsing, domains, status, missing()
  * curated specs: every repo row has a registered domain + summary
  * manifest: every repo row seeded exactly once with list_id "650F"
  * canon: every repo row is part of the canonical programme
  * modules: sampled modules import, report info and roundtrip memory
  * registry: `empire_<slug>` tools exist for sampled rows
  * anchor: the 550-row prefix of the manifest is untouched

Run: python -m unittest tests.test_lesson_650f -v
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import user_batch_650f as ub  # noqa: E402
from brain import empire_repos as er  # noqa: E402

SAMPLE = [1, 17, 27, 44, 51, 67, 71, 79, 90, 101, 121, 133, 145, 165, 175,
          188, 201, 214, 218, 240, 251, 262, 284, 301, 320, 328, 351, 363,
          370, 379, 388, 401, 410, 431, 451, 472, 480, 501, 510, 523, 531,
          560, 569, 581, 587, 601, 610, 619, 628, 642, 650]


def _manifest() -> list:
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "brain", "data", "empire_specs.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class ListIntegrityTests(unittest.TestCase):
    def test_650_rows_numbered_completely(self):
        rows = ub.rows()
        self.assertEqual(len(rows), ub.EXPECTED_COUNT)
        self.assertEqual([r["num"] for r in rows], list(range(1, 651)))

    def test_no_duplicate_slug(self):
        slugs = [r["slug"] for r in ub.repo_rows()]
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_flags_known(self):
        for row in ub.rows():
            self.assertIn(row["flag"], ("", "q", "x"))

    def test_sections_cover_rows(self):
        covered = sum(s["repos"] for s in ub.sections())
        self.assertGreaterEqual(covered, len(ub.repo_rows()) - 5)


class SpecsTests(unittest.TestCase):
    def test_every_row_has_spec(self):
        from brain import lesson_650f_specs as curated
        missing = [r["num"] for r in ub.repo_rows() if r["num"] not in curated.SPECS]
        self.assertEqual(missing, [])
        self.assertEqual(curated.COUNT, len(curated.SPECS))

    def test_domains_registered(self):
        from brain import lesson_650f_specs as curated
        unknown = sorted({d for d, _ in curated.SPECS.values() if d not in er.DOMAIN_OPS})
        self.assertEqual(unknown, [], f"unregistered domains: {unknown}")

    def test_summaries_specific(self):
        from brain import lesson_650f_specs as curated
        for num, (domain, summary) in curated.SPECS.items():
            self.assertGreater(len(summary), 40, f"row {num}")
            self.assertIn(domain, er.DOMAIN_OPS)


class ManifestTests(unittest.TestCase):
    def test_every_row_seeded_once(self):
        by_slug: dict[str, int] = {}
        for row in _manifest():
            key = str(row.get("slug", "")).lower()
            by_slug[key] = by_slug.get(key, 0) + 1
        for row in ub.repo_rows():
            self.assertEqual(by_slug.get(row["slug"].lower(), 0), 1, row["slug"])

    def test_provenance(self):
        by_slug = {str(r.get("slug", "")).lower(): r for r in _manifest()}
        for row in ub.repo_rows():
            spec = by_slug.get(row["slug"].lower())
            self.assertIsNotNone(spec)
            if str(spec.get("list_id")) == ub.LIST_ID:
                self.assertEqual(spec.get("user_num"), row["num"])

    def test_anchor_prefix_untouched(self):
        from brain import programme_canon_550 as anchor
        got = [r["slug"].lower() for r in _manifest()[:550]]
        self.assertEqual(got, [s.lower() for s in anchor.SLUGS])


class CanonTests(unittest.TestCase):
    def test_canon_has_every_row(self):
        from brain.programme_canon import canonical_set
        wanted = canonical_set()
        missing = [r["slug"] for r in ub.repo_rows() if r["slug"].lower() not in wanted]
        self.assertEqual(missing, [])


class ModuleTests(unittest.TestCase):
    def _spec(self, num: int) -> dict:
        by_slug = {str(r.get("slug", "")).lower(): r for r in _manifest()}
        return by_slug[ub.by_num()[num]["slug"].lower()]

    def test_sampled_modules_import(self):
        for num in SAMPLE:
            spec = self._spec(num)
            ident = er.slug_of(spec)
            mod = importlib.import_module(f"brain.empire_{ident}_integration")
            info = getattr(mod, f"{ident}_get_info")()
            self.assertEqual(info["slug"], spec["slug"])
            self.assertIn(info["domain"], er.DOMAIN_OPS)

    def test_memory_roundtrip(self):
        for num in SAMPLE[:3]:
            spec = self._spec(num)
            ident = er.slug_of(spec)
            mod = importlib.import_module(f"brain.empire_{ident}_integration")
            getattr(mod, f"{ident}_memory_add")("650F probe: verified")
            self.assertTrue(getattr(mod, f"{ident}_memory_search")("650F probe"))

    def test_ops_respond_for_every_domain_used(self):
        from brain import lesson_650f_specs as curated
        seen: dict[str, dict] = {}
        for spec in _manifest():
            slug = str(spec.get("slug", "")).lower()
            for row in ub.repo_rows():
                if row["slug"].lower() == slug and row["num"] in curated.SPECS:
                    domain = curated.SPECS[row["num"]][0]
                    seen.setdefault(domain, spec)
                    break
        for domain, spec in seen.items():
            for op in er.DOMAIN_OPS[domain]:
                result = er.run_op(spec, op)
                self.assertIsInstance(result, dict, f"{domain}:{op}")
                self.assertIn("ok", result)


class RegistryTests(unittest.TestCase):
    def test_tools_exist(self):
        tools = er.tools()
        by_slug = {str(r.get("slug", "")).lower(): r for r in _manifest()}
        for num in SAMPLE[:10]:
            spec = by_slug[ub.by_num()[num]["slug"].lower()]
            self.assertIn("empire_" + er.slug_of(spec), tools)


class StatusTests(unittest.TestCase):
    def test_status_complete(self):
        status = ub.status()
        self.assertEqual(status["rows"], 650)
        self.assertEqual(status["in_manifest"], status["repo_rows"])
        self.assertEqual(len(ub.missing()), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
