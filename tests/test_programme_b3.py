"""Programme B3 tests — fintech / security / web3 / health / vendor rows (351-760)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from brain import programme_b2 as b  # noqa: E402
from audit_empire_ops import payload_for  # noqa: E402


class SeedTests(unittest.TestCase):
    def test_b3_rows_loaded(self):
        rows = b.specs("B3")
        self.assertGreaterEqual(len(rows), 350)
        nums = [r["num"] for r in rows]
        self.assertEqual(nums, sorted(nums))
        self.assertGreaterEqual(min(nums), 351)
        self.assertLessEqual(max(nums), 760)

    def test_every_row_has_domain_and_ops(self):
        for row in b.specs("B3"):
            self.assertIn(row["domain"], b.OPS_OF_DOMAIN, row["slug"])
            self.assertGreaterEqual(len(row["ops"]), 3)

    def test_duplicates_are_previously_integrated(self):
        dups = [r for r in b.specs("B3") if r.get("duplicate_of")]
        self.assertGreaterEqual(len(dups), 50)
        reasons = {r["duplicate_of"] for r in dups}
        self.assertTrue(reasons <= {"empire_550", "existing_integration", "same_list"})

    def test_known_duplicate_is_a_real_tool(self):
        from brain.tool_registry import TOOLS
        self.assertEqual({r["slug"]: r["duplicate_of"] for r in b.specs("B3")}
                         .get("plaid/plaid-python"), "empire_550")
        self.assertIn("empire_plaid_plaid_python", TOOLS)


class OpsTests(unittest.TestCase):
    def test_every_assigned_op_exists_natively(self):
        from brain import empire_repos as er
        missing = set()
        for row in b.specs("B3"):
            for op in row["ops"]:
                if op not in er.OP_IMPL:
                    missing.add(op)
        self.assertEqual(missing, set(), "ops not implemented: %s" % missing)

    def test_demo_call_works_for_every_active_repo(self):
        failures = []
        for spec in b.active_specs("B3"):
            out = b.run_repo(spec["slug"])
            if not out.get("ok"):
                failures.append((spec["slug"], out.get("error")))
        self.assertEqual(failures, [], failures[:5])

    def test_every_op_passes_with_real_inputs(self):
        failures = []
        for spec in b.active_specs("B3"):
            for op in spec["ops"]:
                out = b.run_repo(spec["slug"], op, **payload_for(op))
                if not out.get("ok"):
                    failures.append((spec["slug"], op, out.get("error")))
        self.assertEqual(failures, [], failures[:5])

    def test_unknown_repo_rejected(self):
        self.assertFalse(b.run_repo("nope/nope")["ok"])


class RegistryAndRoutingTests(unittest.TestCase):
    def test_b3_tools_registered(self):
        from brain.tool_registry import TOOLS
        self.assertIn("b3_status", TOOLS)
        self.assertIn("b3_route", TOOLS)
        active = b.active_specs("B3")
        key = b.slug_of(active[0])
        self.assertIn(key, TOOLS)
        self.assertTrue(TOOLS[key]["func"]()["ok"])
        self.assertGreaterEqual(TOOLS["b3_status"]["func"]()["active"], 100)

    def test_route_finds_security_and_web3(self):
        sec = b.b3_route("triage malware samples and map the attack", 3)
        self.assertTrue(sec["ok"])
        self.assertTrue(any(r["category"] in ("malware", "soc", "dfir", "red_team")
                            for r in sec["routes"]))
        chain = b.b3_route("send a wallet transaction and estimate gas", 3)
        self.assertTrue(chain["ok"])
        self.assertTrue(any(r["category"] in ("web3", "defi") for r in chain["routes"]))

    def test_hint_quiet_for_chat(self):
        self.assertEqual(b.b3_hint("kya haal hai bhai"), "")
        self.assertIn("[PROGRAMME B3", b.b3_hint("estimate gas for a wallet transaction"))


class CanonicalTests(unittest.TestCase):
    def test_b3_canonical_rows_verified_live(self):
        rows = [r for r in b.specs("B3") if r.get("canonical_slug")]
        self.assertGreaterEqual(len(rows), 14)
        verified = [r for r in rows if r.get("link_status") == "live_canonical"]
        self.assertGreaterEqual(len(verified), 14)
        for row in verified:
            self.assertEqual(row["canonical_link"], "live")

    def test_b3_status_counts_canonical(self):
        self.assertGreaterEqual(b.b3_status().get("canonical_resolved", 0), 14)


if __name__ == "__main__":
    unittest.main(verbosity=2)
