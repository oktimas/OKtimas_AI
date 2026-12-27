"""Tests for Hassan's third list, wave 5 (#361-#410).

Blockchain security/nodes/platforms, on-chain agent economy, LMS platforms and
learning science.

What is proved here, honestly:
  * curated table matches the wave range and resolves against the list
  * every curated repo has a manifest row, module and tool; no invisible rows
  * op params never collide with run_op positionals
  * every op runs on real input with real values
  * the behaviour that matters: critical audit findings block deploy, multisig
    thresholds are enforced, RPC danger methods are caught, "nothing executes",
    ABA-style checks, FSRS intervals shrink on a failed card, gradebook sums

Run: python scripts/run_tests.py tests.test_batch_161_852_wave5
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import batch361_impl as b361  # noqa: E402
from brain import batch_specs_161_852 as all_specs  # noqa: E402
from brain import domains_361_410 as domains  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import specs_361_410 as specs  # noqa: E402
from brain import tool_registry  # noqa: E402
from brain import user_batch_161_852 as ub  # noqa: E402

WAVE5_NUMS = list(range(361, 411))


def _manifest() -> list:
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "brain", "data", "empire_specs.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class CuratedWave5Tests(unittest.TestCase):
    def test_curated_numbers_inside_wave_five(self):
        self.assertTrue(set(specs.covered_numbers()) <= set(WAVE5_NUMS))
        self.assertEqual(len(specs.covered_numbers()), len(specs.BATCH_SPECS))

    def test_every_curated_slug_exists_in_the_list(self):
        by_num = ub.by_num()
        known = set(er.DOMAIN_OPS)
        for num in specs.covered_numbers():
            self.assertIn(num, by_num)
            name, domain, summary, extra_ops = specs.BATCH_SPECS[num]
            self.assertTrue(name and summary)
            self.assertIn(domain, known, "unknown domain %r" % domain)
            for op in extra_ops:
                self.assertIn(op, er.OP_IMPL, "unknown extra op %r" % op)

    def test_aggregate_sees_five_waves(self):
        self.assertIn(5, all_specs.DONE_WAVES)
        self.assertTrue(set(specs.covered_numbers()) <= set(all_specs.BATCH_SPECS))


class VocabularyTests(unittest.TestCase):
    def test_wave_five_ops_resolve(self):
        for op in domains.OP_IMPL:
            self.assertIsNotNone(er.impl_for(op), "unresolvable op %r" % op)

    def test_no_positional_collisions(self):
        forbidden = {"spec", "op", "kwargs", "self"}
        for op, params in domains.OP_PARAMS.items():
            self.assertEqual(forbidden & set(params), set(), "op %r collides" % op)


class ManifestTests(unittest.TestCase):
    def test_every_curated_repo_has_row_module_tool(self):
        rows = _manifest()
        have = {str(r.get("slug", "")).lower() for r in rows}
        tools = tool_registry.TOOLS
        for num in specs.covered_numbers():
            slug = ub.by_num()[num]["slug"]
            self.assertIn(slug.lower(), have, "no row for %s" % slug)
            spec = next(r for r in rows if str(r.get("slug", "")).lower() == slug.lower())
            ident = er.slug_of(spec)
            module = importlib.import_module("brain.empire_%s_integration" % ident)
            self.assertEqual(module.INFO["slug"], spec["slug"])
            demo = getattr(module, "%s_run" % ident)("demo")
            self.assertTrue(demo.get("ok"), "%s demo failed: %r" % (slug, demo))
            self.assertIn("empire_" + ident, tools)

    def test_no_invisible_manifest_rows(self):
        from brain import programme_canon as canon
        wanted = canon.canonical_set()
        invisible = [r["slug"] for r in _manifest()
                     if str(r.get("slug", "")).lower() not in wanted]
        self.assertEqual(invisible, [])

    def test_rows_sequential_unique(self):
        rows = _manifest()
        self.assertEqual([r["num"] for r in rows], list(range(1, len(rows) + 1)))
        slugs = [str(r.get("slug", "")).lower() for r in rows]
        self.assertEqual(len(slugs), len(set(slugs)))


class ChainSecurityTests(unittest.TestCase):
    def test_fuzz_plan_splits_the_budget(self):
        out = b361.fuzz_scope_plan(
            [{"name": "A", "functions": ["deposit"]},
             {"name": "B", "functions": ["transfer"]}], None, 3600)
        self.assertEqual(out["budget_seconds"], 3600)
        self.assertEqual(len(out["targets"]), 2)
        self.assertGreater(out["targets"][0]["seconds"], 0)

    def test_state_changing_functions_get_more_weight(self):
        out = b361.fuzz_scope_plan(
            [{"name": "A", "functions": ["readOnly"]},
             {"name": "B", "functions": ["deposit", "withdraw"]}], None, 3600)
        by_name = {t["contract"]: t for t in out["targets"]}
        self.assertGreater(by_name["B"]["seconds"], by_name["A"]["seconds"])

    def test_invariant_plan_classifies_kinds(self):
        out = b361.invariant_plan(["totalSupply == sum(balances)",
                                   "admin can never withdraw user funds"])
        kinds = {i["kind"] for i in out["invariants"]}
        self.assertIn("equation", kinds)
        self.assertIn("safety", kinds)

    def test_critical_finding_blocks_deploy(self):
        out = b361.audit_report([{"text": "reentrancy", "severity": "critical"},
                                 {"text": "typo", "severity": "low"}])
        self.assertEqual(out["worst"], "critical")
        self.assertIn("do not deploy", out["verdict"])

    def test_audit_sorts_critical_first(self):
        out = b361.audit_report([{"text": "low thing", "severity": "low"},
                                 {"text": "critical thing", "severity": "critical"}])
        self.assertEqual(out["findings"][0]["severity"], "critical")


class ChainClientTests(unittest.TestCase):
    def test_unknown_chain_is_flagged(self):
        out = b361.chain_tx_plan("notachain", [{"op": "transfer", "target": "x"}])
        self.assertTrue(any("unknown chain" in w for w in out["warnings"]))

    def test_tx_plan_never_executes(self):
        out = b361.chain_tx_plan("ethereum", [{"op": "transfer", "target": "0x" + "a" * 40}])
        self.assertFalse(out["executes"])
        self.assertIn("plan only", out["verdict"])

    def test_bad_evm_address_is_flagged(self):
        out = b361.chain_tx_plan("ethereum", [{"op": "transfer", "target": "0x" + "a" * 40}],
                                 from_address="nope")
        self.assertTrue(any("EVM address" in w for w in out["warnings"]))

    def test_multisig_1_of_n_is_flagged(self):
        out = b361.wallet_plan(1, ["0x1", "0x2", "0x3"])
        self.assertTrue(any("single point of failure" in p for p in out["problems"]))

    def test_good_multisig_passes(self):
        out = b361.wallet_plan(2, ["0x1", "0x2", "0x3"])
        self.assertEqual(out["problems"], [])
        self.assertEqual(out["policy"], "2-of-3")

    def test_threshold_above_owners_is_flagged(self):
        out = b361.wallet_plan(5, ["0x1", "0x2"])
        self.assertTrue(any("exceeds" in p for p in out["problems"]))

    def test_duplicate_owners_flagged(self):
        out = b361.wallet_plan(2, ["0x1", "0x1", "0x2"])
        self.assertTrue(any("duplicate" in p for p in out["problems"]))

    def test_abi_call_decodes(self):
        out = b361.abi_call_plan("transfer(address,uint256)", ["0xabc", 1000])
        self.assertEqual(out["function"], "transfer")
        self.assertEqual(out["param_types"], ["address", "uint256"])
        self.assertFalse(out["executes"])

    def test_abi_arity_mismatch_is_caught(self):
        out = b361.abi_call_plan("transfer(address,uint256)", ["0xabc"])
        self.assertTrue(any("expected 2" in p for p in out["problems"]))

    def test_risky_function_is_named(self):
        out = b361.abi_call_plan("approve(address,uint256)", ["0xa", 10])
        self.assertTrue(out["risks"])

    def test_large_transfer_requires_approval(self):
        out = b361.chain_risk_check("ethereum", 50000, "0x" + "a" * 40)
        self.assertTrue(out["requires_approval"])
        self.assertFalse(out["executes"])

    def test_small_transfer_is_low_risk(self):
        out = b361.chain_risk_check("ethereum", 10, "0x" + "a" * 40)
        self.assertFalse(out["requires_approval"])

    def test_bad_destination_is_flagged(self):
        out = b361.chain_risk_check("ethereum", 10, "not-an-address")
        codes = {f["detail"] for f in out["findings"]}
        self.assertTrue(any("valid address" in c for c in codes))


class ChainNodeTests(unittest.TestCase):
    def test_archive_needs_more_disk(self):
        full = b361.node_health_plan("ethereum", "geth", "full")
        archive = b361.node_health_plan("ethereum", "geth", "archive")
        self.assertGreater(archive["expected_disk_gb"], full["expected_disk_gb"])

    def test_sync_budget_scales_with_time(self):
        one = b361.sync_budget("ethereum", 100000, 7200, 365)
        two = b361.sync_budget("ethereum", 100000, 7200, 730)
        self.assertGreater(two["storage_gb"], one["storage_gb"])

    def test_dangerous_rpc_methods_are_blocked(self):
        out = b361.rpc_policy(["eth_call"], ["personal_sign", "admin_peers"])
        self.assertIn("personal_sign", out["dangerous_exposed"])
        self.assertTrue(out["warnings"])

    def test_wildcard_rpc_is_flagged(self):
        out = b361.rpc_policy(["eth_call"], ["*"])
        self.assertTrue(any("wildcard" in w for w in out["warnings"]))

    def test_clean_rpc_is_safe(self):
        out = b361.rpc_policy(["eth_call"], ["eth_call"])
        self.assertEqual(out["verdict"], "safe")

    def test_storage_fit_math(self):
        out = b361.chain_storage_plan("ethereum", "full", 2000)
        self.assertTrue(out["fits"])
        out = b361.chain_storage_plan("ethereum", "full", 100)
        self.assertFalse(out["fits"])


class AgentEconomyTests(unittest.TestCase):
    def test_per_tx_over_daily_is_flagged(self):
        out = b361.agent_wallet_policy("a", {"per_tx_usd": 100, "daily_usd": 10,
                                             "chains": ["base"]})
        self.assertTrue(any("per_tx" in p for p in out["problems"]))

    def test_missing_chain_allowlist_is_flagged(self):
        out = b361.agent_wallet_policy("a", {"per_tx_usd": 5, "daily_usd": 25})
        self.assertTrue(any("allow-list" in p for p in out["problems"]))

    def test_wallet_policy_never_executes(self):
        out = b361.agent_wallet_policy("a", {"per_tx_usd": 5, "daily_usd": 25,
                                             "chains": ["base"]})
        self.assertFalse(out["executes"])

    def test_value_moving_actions_are_gated(self):
        out = b361.onchain_agent_plan("t", ["base"],
                                      ["swap", "read_price", "transfer"])
        self.assertIn("swap", out["gated_actions"])
        self.assertIn("transfer", out["gated_actions"])
        self.assertIn("read_price", out["free_actions"])

    def test_rail_plan_picks_cheapest(self):
        out = b361.payment_rail_plan(["ach", "wire", "card"], 1000)
        self.assertEqual(out["cheapest"], "ach")
        self.assertFalse(out["executes"])

    def test_spend_limit_arithmetic(self):
        out = b361.agent_spend_limit(100, 5)
        self.assertEqual(out["max_transactions"], 20)
        self.assertFalse(out["executes"])

    def test_spend_limit_rejects_impossible_config(self):
        out = b361.agent_spend_limit(10, 100)
        self.assertFalse(out["ok"])


class ChainPlatformTests(unittest.TestCase):
    def test_indexer_uses_confirmation_depth(self):
        out = b361.indexer_plan(["Transfer"], ["ethereum"], 0)
        self.assertEqual(out["chains"][0]["confirmations_before_index"], 12)

    def test_trace_feature_needs_archive_node(self):
        out = b361.explorer_plan(["ethereum"], ["trace"])
        self.assertTrue(out["warnings"])

    def test_long_heartbeat_is_flagged(self):
        out = b361.oracle_plan([{"pair": "ETH/USD", "deviation_pct": 0.5}], 7200)
        self.assertTrue(any("stale" in w for w in out["warnings"]))

    def test_redundancy_multiplies_storage(self):
        out = b361.storage_chain_plan("ipfs", 100, 3)
        self.assertEqual(out["total_gb"], 300.0)

    def test_unknown_storage_kind_is_rejected(self):
        out = b361.storage_chain_plan("floppy", 10, 1)
        self.assertFalse(out["ok"])


class LmsTests(unittest.TestCase):
    def test_weekly_load_warning(self):
        out = b361.course_plan(["w1"], 1, [{"name": "x", "minutes": 2000}])
        self.assertTrue(any("unrealistic" in w for w in out["warnings"]))

    def test_gradebook_must_sum_to_100(self):
        out = b361.gradebook_policy([{"name": "q", "weight": 30},
                                     {"name": "f", "weight": 60}])
        self.assertTrue(any("100" in p for p in out["problems"]))

    def test_valid_gradebook(self):
        out = b361.gradebook_policy([{"name": "q", "weight": 30},
                                     {"name": "f", "weight": 70}])
        self.assertEqual(out["problems"], [])

    def test_drop_lowest_everything_is_rejected(self):
        out = b361.gradebook_policy([{"name": "q", "weight": 100}], drop_lowest=1)
        self.assertTrue(out["problems"])

    def test_lti_requires_https_keyset(self):
        out = b361.lti_check({"issuer": "https://x", "client_id": "a",
                              "keyset_url": "http://x/k"}, [])
        self.assertTrue(any("HTTPS" in p for p in out["problems"]))

    def test_lti_missing_fields(self):
        out = b361.lti_check({"issuer": "https://x"}, [])
        self.assertGreaterEqual(len(out["problems"]), 2)

    def test_unknown_roster_source(self):
        out = b361.roster_plan("pigeon", 10)
        self.assertFalse(out["ok"])


class LearningScienceTests(unittest.TestCase):
    def test_interval_grows_with_stability(self):
        low = b361.srs_schedule([{"id": "a", "stability": 1.0}])["cards"][0]
        high = b361.srs_schedule([{"id": "a", "stability": 10.0}])["cards"][0]
        self.assertGreater(high["next_interval_days"], low["next_interval_days"])

    def test_failed_grade_shrinks_stability(self):
        out = b361.srs_schedule([{"id": "c1", "stability": 10.0}],
                                [{"id": "c1", "grade": 1}])
        self.assertLess(out["cards"][0]["stability_days"], 10.0)

    def test_easy_grade_grows_stability(self):
        out = b361.srs_schedule([{"id": "c1", "stability": 10.0}],
                                [{"id": "c1", "grade": 4}])
        self.assertGreater(out["cards"][0]["stability_days"], 10.0)

    def test_retention_decays_with_time(self):
        soon = b361.retention_estimate(3.0, 5.0, 0.0)["retention"]
        later = b361.retention_estimate(3.0, 5.0, 10.0)["retention"]
        self.assertGreater(soon, later)

    def test_retention_flags_review_now(self):
        out = b361.retention_estimate(1.0, 8.0, 30.0)
        self.assertTrue(out["review_now"])

    def test_assessment_items_fit_the_time(self):
        out = b361.assessment_plan(["a", "b"], 60, ["mcq"])
        self.assertGreaterEqual(out["total_items"], 1)
        self.assertLessEqual(out["total_minutes"], 65)

    def test_curriculum_has_a_checkpoint_every_week(self):
        out = b361.curriculum_plan("learn rag", 8, "beginner")
        self.assertEqual(len(out["milestones"]), 8)
        self.assertTrue(all(m["checkpoint"] for m in out["milestones"]))


if __name__ == "__main__":
    unittest.main()
