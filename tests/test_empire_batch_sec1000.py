"""Tests for Hassan's twelfth repo list (#1-#1000, batch sec1000).

Covers, without mocks:
  * the list itself (1000 exact rows, user numbering, flags)
  * the GitHub verification evidence (990 live, 10 gone)
  * the alias evidence (6 proven successors, 4 reported `none`, nothing invented)
  * curated specs (complete, registered domains, honest summaries)
  * canon + manifest alignment (anchor untouched, order identical, numbers 1..N)
  * the generated module contract for every seeded repo
  * the native engines of this batch's new domains
  * the registry entry the agent calls
  * licence honesty (nothing invented, unverified stays visible)

Run: python -m unittest tests.test_empire_batch_sec1000 -v
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_domains_lesson_sec1000 as dom  # noqa: E402
from brain import empire_impl_lesson_sec1000 as impl  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import lesson_sec1000_specs as specs  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import user_batch_sec1000 as ub  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANCHOR_COUNT = 550
DIRECT = 990          # measured by scripts/verify_lesson_sec1000_urls.py
ALIAS = 6             # proven by scripts/resolve_lesson_sec1000_aliases.py
NONE = 4              # rows with no upstream repo behind them
CHECK_FILE = Path(ROOT) / "brain" / "data" / "empire_batch_sec1000_url_check.json"
ALIAS_FILE = Path(ROOT) / "brain" / "data" / "empire_batch_sec1000_aliases.json"
MANIFEST = Path(ROOT) / "brain" / "data" / "empire_specs.json"
LIST_ID = "sec1000"


class ListTests(unittest.TestCase):
    def test_list_is_exact(self):
        rows = ub.rows()
        self.assertEqual(len(rows), 1000)
        self.assertEqual([r["num"] for r in rows], list(range(1, 1001)))

    def test_every_row_is_well_formed(self):
        for row in ub.rows():
            self.assertIn(row["flag"], ("", "q"), row["num"])
            self.assertIn("/", row["listed"], row["num"])

    def test_verification_evidence_is_complete(self):
        data = json.loads(CHECK_FILE.read_text(encoding="utf-8"))["rows"]
        self.assertEqual(len(data), 1000)
        ok = [v for v in data.values() if v.get("status") == "ok"]
        gone = [v for v in data.values() if v.get("status") == "not-found"]
        self.assertEqual(len(ok), DIRECT)
        self.assertEqual(len(ok) + len(gone), 1000)

    def test_resolution_is_total_and_honest(self):
        rows = ub.rows()
        direct = [r for r in rows if r["how"] == "direct"]
        alias = [r for r in rows if r["how"] == "alias"]
        none = [r for r in rows if r["how"] == "none"]
        self.assertEqual(len(direct), DIRECT)
        self.assertEqual(len(alias), ALIAS)
        self.assertEqual(len(none), NONE)
        for row in none:
            self.assertEqual(row["slug"], "", row["num"])
            self.assertTrue(row.get("reason"), row["num"])
        for row in direct + alias:
            self.assertIn("/", row["slug"], row["num"])

    def test_alias_evidence_never_accepts_a_fork(self):
        data = json.loads(ALIAS_FILE.read_text(encoding="utf-8"))["rows"]
        for num, row in data.items():
            if row.get("status") == "alias":
                # a curated rename must name the successor org explicitly
                self.assertEqual(row.get("how"), "curated", num)
                self.assertTrue(row.get("full_name", "").count("/") == 1, num)
            else:
                self.assertEqual(row.get("status"), "none", num)
                self.assertTrue(row.get("reason"), num)

    def test_status_counts_match_the_manifest(self):
        status = ub.status()
        self.assertEqual(status["rows"], 1000)
        self.assertEqual(status["no_upstream"], NONE)
        self.assertEqual(status["in_manifest"] + status["missing_from_manifest"],
                         status["unique_slugs"])


class SpecTests(unittest.TestCase):
    def test_specs_cover_every_repo_row(self):
        nums = {r["num"] for r in ub.repo_rows()}
        self.assertEqual(set(specs.SPECS), nums)

    def test_specs_use_registered_domains_and_real_summaries(self):
        for num, (domain, summary) in specs.SPECS.items():
            self.assertIn(domain, er.DOMAIN_OPS, num)
            self.assertGreater(len(summary), 30, num)
            self.assertTrue(summary.endswith("."), num)

    def test_no_generic_domain_was_used(self):
        self.assertNotIn("general", {d for d, _ in specs.SPECS.values()})

    def test_security_batch_uses_security_vocabulary(self):
        domains = {d for d, _ in specs.SPECS.values()}
        for expected in ("vuln-management", "web-pentest", "attack-surface",
                         "dfir-forensics", "malware-analysis", "detection-engineering",
                         "threat-intel", "supply-chain", "llm-security", "honeypot"):
            self.assertIn(expected, domains, expected)


class DomainTests(unittest.TestCase):
    def test_every_new_domain_has_ops_and_params(self):
        self.assertGreaterEqual(len(dom.DOMAINS), 20)
        for domain, spec_map in dom.DOMAINS.items():
            self.assertTrue(spec_map, domain)
            for op, (engine, title, detail) in spec_map.items():
                self.assertIn(engine, dom.ENGINE_PARAMS, op)
                self.assertTrue(title, op)
                self.assertTrue(detail, op)
                self.assertEqual(dom.OP_PARAMS[op], dom.ENGINE_PARAMS[engine], op)
                self.assertEqual(dom.OP_ENGINE[op], engine, op)

    def test_op_names_are_namespaced_and_unique(self):
        ops = [op for spec_map in dom.DOMAINS.values() for op in spec_map]
        self.assertEqual(len(ops), len(set(ops)))
        for op in ops:
            self.assertTrue(op[0].isalpha(), op)
            self.assertIn(op.split("_")[0], ("nsm", "vuln", "edr", "siem", "det", "ti",
                                             "re", "binexp", "exploit", "postex", "c2",
                                             "ad", "phish", "honeypot", "hardening",
                                             "sandbox", "lab", "ca", "llm", "report",
                                             "docs"), op)

    def test_every_new_op_is_callable_and_returns_a_dict(self):
        self.assertEqual(impl.op_count(), len(dom.OP_TITLE))
        for op in dom.OP_TITLE:
            fn = getattr(impl, op, None)
            self.assertTrue(callable(fn), op)
            result = fn()
            self.assertIsInstance(result, dict, op)
            self.assertTrue(result, op)

    def test_new_domains_are_merged_into_the_programme(self):
        for domain, ops in dom.DOMAIN_OPS.items():
            self.assertIn(domain, er.DOMAIN_OPS, domain)
            for op in ops:
                self.assertIn(op, er.OP_IMPL, op)


class CanonTests(unittest.TestCase):
    def test_anchor_is_untouched(self):
        from brain.programme_canon_550 import SLUGS as ANCHOR
        slugs = canon.canonical_slugs()
        self.assertEqual([s.lower() for s in slugs[:ANCHOR_COUNT]],
                         [s.lower() for s in ANCHOR])

    def test_every_verified_slug_is_in_canon(self):
        wanted = {r["slug"].lower() for r in ub.repo_rows()}
        have = {s.lower() for s in canon.canonical_slugs()}
        self.assertEqual(wanted - have, set())

    def test_canon_has_no_duplicates(self):
        slugs = [s.lower() for s in canon.canonical_slugs()]
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_programme_module_matches_the_evidence(self):
        from brain import programme_lesson_sec1000 as prog
        self.assertEqual(prog.COUNT, len(ub.repo_rows()))
        self.assertEqual([s.lower() for s in prog.LESSON_SLUGS],
                         [r["slug"].lower() for r in ub.repo_rows()])


class ManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.mine = [r for r in cls.rows if str(r.get("list_id", "")) == LIST_ID]

    def test_batch_rows_are_seeded(self):
        self.assertEqual(len(self.mine), 590)

    def test_numbers_are_gap_free(self):
        nums = [r.get("num") for r in self.rows]
        self.assertEqual(nums, list(range(1, len(self.rows) + 1)))

    def test_batch_rows_are_complete(self):
        for row in self.mine:
            self.assertTrue(row.get("slug"), row.get("num"))
            self.assertTrue(row.get("name"), row.get("num"))
            self.assertTrue(row.get("domain"), row.get("num"))
            self.assertTrue(row.get("summary"), row.get("num"))
            self.assertIn(row.get("license"), (
                "MIT", "Apache-2.0", "GPL-3.0", "GPL-2.0", "AGPL-3.0", "BSD-3-Clause",
                "BSD-2-Clause", "MPL-2.0", "LGPL-3.0", "LGPL-2.1", "ISC", "CC0-1.0",
                "CC-BY-4.0", "CC-BY-SA-4.0", "Unlicense", "Artistic-2.0", "WTFPL",
                "NOASSERTION", "unverified"), row.get("num"))

    def test_unverified_licences_are_not_claimed_as_verified(self):
        for row in self.mine:
            if row.get("license") in ("NOASSERTION", "unverified"):
                self.assertFalse(row.get("license_verified"), row.get("num"))


class ModuleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.mine = [r for r in cls.rows if str(r.get("list_id", "")) == LIST_ID]

    def test_every_module_imports_with_the_contract(self):
        for row in self.mine:
            ident = er.slug_of(row)
            path = Path(ROOT) / "brain" / ("empire_%s_integration.py" % ident)
            self.assertTrue(path.exists(), ident)
            mod = importlib.import_module("brain.empire_%s_integration" % ident)
            self.assertTrue(getattr(mod, "is_%s_available" % ident)(), ident)
            info = getattr(mod, "%s_get_info" % ident)()
            self.assertEqual(info["slug"], row["slug"], ident)
            self.assertEqual(info["domain"], row["domain"], ident)
            self.assertIn("ops", info, ident)
            self.assertTrue(info["ops"], ident)
            self.assertTrue(getattr(mod, "%s_memory_add" % ident)("probe"), ident)
            hits = getattr(mod, "%s_memory_search" % ident)("probe")
            self.assertIsInstance(hits, list, ident)
            run = getattr(mod, "%s_run" % ident)("demo")
            self.assertIsInstance(run, dict, ident)

    def test_every_module_is_discoverable_in_tools(self):
        tools = er.tools()
        for row in self.mine:
            tool = "empire_%s" % er.slug_of(row)
            self.assertIn(tool, tools, tool)
            self.assertTrue(callable(tools[tool]["func"]), tool)

    def test_one_module_runs_a_real_op(self):
        # any row this batch owns (famous repos such as nmap were already seeded
        # by an earlier batch and are never re-owned here)
        row = self.mine[0]
        ident = er.slug_of(row)
        mod = importlib.import_module("brain.empire_%s_integration" % ident)
        run = getattr(mod, "%s_run" % ident)
        info = getattr(mod, "%s_get_info" % ident)()
        op = info["ops"][0]
        result = run(op, target="probe", goal="verify op wiring")
        self.assertIsInstance(result, dict)
        self.assertTrue(result)


class RegistryTests(unittest.TestCase):
    def test_tracker_is_registered_and_honest(self):
        from brain import tool_registry as reg
        self.assertIn("user_batch_sec1000", reg.TOOLS)
        out = reg.TOOLS["user_batch_sec1000"]["func"](action="status")
        self.assertTrue(out["ok"])
        self.assertEqual(out["rows"], 1000)
        self.assertEqual(out["no_upstream"], NONE)
        unresolved = reg.TOOLS["user_batch_sec1000"]["func"](action="unresolved")
        self.assertEqual(unresolved["count"], NONE)


if __name__ == "__main__":
    unittest.main()
