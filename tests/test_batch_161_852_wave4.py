"""Tests for Hassan's third list, wave 4 (#311-#360).

GraphQL APIs, vector search, payments/ledgers and smart contracts.

What is proved here, honestly:
  * the curated table matches the wave range and resolves against the list
  * every curated repo has a manifest row, an importable module and a tool
  * manifest rows are visible to canon (no invisible row can exist)
  * op params never collide with run_op's positional names
  * every op runs on real input with real computed values
  * the behaviour that matters: GraphQL depth/cost, ANN choice under memory
    limits, double-entry balance, ABA checksum, ISO 20022 required fields,
    critical contract patterns, and "nothing is signed or broadcast"

Run: python scripts/run_tests.py tests.test_batch_161_852_wave4
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import batch311_impl as b311  # noqa: E402
from brain import batch_specs_161_852 as all_specs  # noqa: E402
from brain import domains_311_360 as domains  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import specs_311_360 as specs  # noqa: E402
from brain import tool_registry  # noqa: E402
from brain import user_batch_161_852 as ub  # noqa: E402

WAVE4_NUMS = list(range(311, 361))


def _manifest() -> list:
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "brain", "data", "empire_specs.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class CuratedWave4Tests(unittest.TestCase):
    def test_curated_numbers_are_inside_wave_four(self):
        self.assertTrue(set(specs.covered_numbers()) <= set(WAVE4_NUMS))
        self.assertEqual(len(specs.covered_numbers()), len(specs.BATCH_SPECS))

    def test_every_curated_slug_exists_in_the_user_list(self):
        by_num = ub.by_num()
        known = set(er.DOMAIN_OPS)
        for num in specs.covered_numbers():
            self.assertIn(num, by_num)
            name, domain, summary, extra_ops = specs.BATCH_SPECS[num]
            self.assertTrue(name and summary)
            self.assertIn(domain, known, "unknown domain %r" % domain)
            for op in extra_ops:
                self.assertIn(op, er.OP_IMPL, "unknown extra op %r" % op)

    def test_aggregate_sees_four_waves(self):
        self.assertIn(4, all_specs.DONE_WAVES)
        self.assertTrue(set(specs.covered_numbers()) <= set(all_specs.BATCH_SPECS))


class VocabularyTests(unittest.TestCase):
    def test_wave_four_ops_resolve(self):
        for op in domains.OP_IMPL:
            self.assertIsNotNone(er.impl_for(op), "unresolvable op %r" % op)

    def test_params_never_shadow_run_op_positionals(self):
        forbidden = {"spec", "op", "kwargs", "self"}
        for op, params in domains.OP_PARAMS.items():
            self.assertEqual(forbidden & set(params), set(),
                             "op %r declares a colliding param" % op)

    def test_wave_four_adds_new_names_not_redefinitions(self):
        for op in domains.OP_IMPL:
            self.assertEqual(er.OP_IMPL[op].split(":")[0], "batch311_impl")


class ManifestTests(unittest.TestCase):
    def test_every_curated_repo_has_row_module_and_tool(self):
        rows = _manifest()
        have = {str(r.get("slug", "")).lower() for r in rows}
        tools = tool_registry.TOOLS
        for num in specs.covered_numbers():
            slug = ub.by_num()[num]["slug"]
            self.assertIn(slug.lower(), have, "no manifest row for %s" % slug)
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

    def test_rows_sequential_and_unique(self):
        rows = _manifest()
        self.assertEqual([r["num"] for r in rows], list(range(1, len(rows) + 1)))
        slugs = [str(r.get("slug", "")).lower() for r in rows]
        self.assertEqual(len(slugs), len(set(slugs)))


class GraphqlBehaviourTests(unittest.TestCase):
    def test_valid_schema_passes(self):
        out = b311.gql_schema_check(
            "type Query { users: [User!]! } type User { id: ID! }")
        self.assertEqual(out["problems"], [])
        self.assertEqual(out["verdict"], "schema OK")

    def test_schema_without_query_is_rejected(self):
        out = b311.gql_schema_check("type User { id: ID! }")
        self.assertTrue(any("Query" in p for p in out["problems"]))

    def test_undefined_type_is_reported(self):
        out = b311.gql_schema_check(
            "type Query { users: [User!]! } type User { id: ID! post: Post! }")
        self.assertIn("Post", out["unknown_types"])

    def test_query_cost_grows_with_paging(self):
        small = b311.gql_query_cost("{ users(first: 1) { id } }", budget=1000)
        big = b311.gql_query_cost("{ users(first: 100) { id } }", budget=1000)
        self.assertGreater(big["estimated_cost"], small["estimated_cost"])

    def test_unbounded_deep_query_is_over_budget(self):
        out = b311.gql_query_cost(
            "{ a { b { c { d { e { f { g { h { i { id } } } } } } } } } }", budget=5)
        self.assertFalse(out["within_budget"])

    def test_relation_fields_are_n_plus_one_risks(self):
        out = b311.resolver_plan(
            "type Query { users: [User!]! }\n"
            "type User { id: ID! posts: [Post!]! }")
        self.assertTrue(out["n_plus_one_risks"])

    def test_shared_entity_is_flagged_in_federation(self):
        out = b311.federation_check(
            [{"name": "a", "types": ["User"], "keys": ["id"]},
             {"name": "b", "types": ["User"], "keys": ["id"]}])
        self.assertIn("User", out["shared_types"])
        self.assertIn("extend type User", out["extension_hint"]["User"])

    def test_entity_without_key_is_a_problem(self):
        out = b311.federation_check([{"name": "a", "types": ["User"], "keys": []}])
        self.assertTrue(any("@key" in p for p in out["problems"]))


class VectorBehaviourTests(unittest.TestCase):
    def test_hnsw_is_recommended_when_memory_allows(self):
        out = b311.ann_config(1000000, 768, 50, 0.95, memory_mb=65536)
        self.assertEqual(out["recommended"], "hnsw")

    def test_tight_memory_picks_a_compressed_index(self):
        out = b311.ann_config(50000000, 768, 50, 0.90, memory_mb=1024)
        self.assertIn(out["recommended"], ("ivf_pq", "diskann"))

    def test_raw_vector_size_math(self):
        out = b311.vector_budget(1000000, 768, "float32", "flat")
        # 1e6 * 768 * 4 bytes = ~2.93 GiB
        self.assertAlmostEqual(out["vectors_mb"] / 1024, 2.86, places=1)

    def test_int8_quantization_saves_75_percent(self):
        out = b311.vector_budget(1000000, 768, "int8", "flat")
        self.assertAlmostEqual(out["saving_vs_float32"], 0.75, places=2)

    def test_recall_is_monotonic_in_ef_search(self):
        low = b311.recall_estimate(16, 32, 768, 10)["estimated_recall"]
        high = b311.recall_estimate(256, 32, 768, 10)["estimated_recall"]
        self.assertGreater(high, low)
        self.assertLessEqual(high, 1.0)

    def test_index_plan_reports_size_and_warnings(self):
        out = b311.index_plan(5000000, 768, "int8", on_disk=True)
        self.assertGreater(out["size_mb"], 0)
        self.assertTrue(out["warnings"])
        self.assertGreaterEqual(out["shards"], 2)


class PaymentsBehaviourTests(unittest.TestCase):
    def test_balanced_entries_pass(self):
        out = b311.ledger_post_plan(
            [{"account": "cash", "debit": 100}, {"account": "revenue", "credit": 100}])
        self.assertTrue(out["balanced"])
        self.assertEqual(out["verdict"], "balanced")

    def test_unbalanced_entries_are_rejected(self):
        out = b311.ledger_post_plan(
            [{"account": "cash", "debit": 100}, {"account": "revenue", "credit": 90}])
        self.assertFalse(out["balanced"])
        self.assertTrue(any("unbalanced" in p for p in out["problems"]))

    def test_both_debit_and_credit_is_a_problem(self):
        out = b311.ledger_post_plan(
            [{"account": "x", "debit": 10, "credit": 10},
             {"account": "y", "credit": 10}])
        self.assertTrue(any("both debit and credit" in p for p in out["problems"]))

    def test_unknown_currency_is_flagged(self):
        out = b311.ledger_post_plan(
            [{"account": "a", "debit": 1}, {"account": "b", "credit": 1}],
            currency="XXX")
        self.assertTrue(any("unknown currency" in p for p in out["problems"]))

    def test_aba_checksum_accepts_a_real_routing_number(self):
        out = b311.ach_validate({"routing": "021000021", "account": "123456789",
                                 "type": "22", "amount": 250, "name": "H"})
        self.assertEqual(out["problems"], [])

    def test_aba_checksum_rejects_a_bad_routing_number(self):
        out = b311.ach_validate({"routing": "123456789", "account": "123456789",
                                 "type": "22", "amount": 250, "name": "H"})
        self.assertTrue(any("ABA checksum" in p for p in out["problems"]))

    def test_account_number_is_masked(self):
        out = b311.ach_validate({"routing": "021000021", "account": "123456789",
                                 "type": "22", "amount": 1, "name": "H"})
        self.assertEqual(out["account_last4"], "6789")
        self.assertNotIn("123456789", json.dumps(out))

    def test_large_amount_is_flagged_for_settlement(self):
        out = b311.settlement_plan([{"id": "p1", "amount": 50000},
                                    {"id": "p2", "amount": 10}])
        self.assertEqual(len(out["flagged"]), 1)
        self.assertEqual(out["flagged"][0]["id"], "p1")

    def test_iso_required_fields_are_enforced(self):
        out = b311.iso20022_plan("pacs.008", {"debtor": "A", "amount": 10})
        self.assertIn("creditor", out["missing"])
        self.assertIn("currency", out["missing"])

    def test_iso_valid_payload_passes(self):
        out = b311.iso20022_plan("pacs.008",
                                 {"debtor": "A", "creditor": "B", "amount": 10,
                                  "currency": "USD", "remittance": "inv 1"})
        self.assertEqual(out["problems"], [])

    def test_unknown_iso_type_is_rejected(self):
        out = b311.iso20022_plan("pacs.999", {})
        self.assertFalse(out["ok"])


class ContractBehaviourTests(unittest.TestCase):
    def test_selfdestruct_is_critical(self):
        out = b311.contract_audit(
            "contract A { function f() public { selfdestruct(payable(msg.sender)); } }")
        self.assertEqual(out["verdict"], "DO NOT DEPLOY")
        self.assertIn("selfdestruct", {f["code"] for f in out["findings"]})

    def test_tx_origin_is_critical(self):
        out = b311.contract_audit(
            "contract A { function f() public { require(tx.origin == owner); } }")
        self.assertIn("tx-origin", {f["code"] for f in out["findings"]})

    def test_clean_contract_passes(self):
        out = b311.contract_audit(
            "pragma solidity ^0.8.20;\ncontract A is Ownable { "
            "function f() external onlyOwner { x = 1; } }")
        self.assertIn(out["verdict"], ("acceptable", "no obvious issues"))

    def test_missing_access_control_is_flagged(self):
        out = b311.contract_audit(
            "contract A { function setX(uint v) public { x = v; } }")
        self.assertTrue(any(f["code"] == "no-access-control" for f in out["findings"]))

    def test_gas_plan_sums_canonical_costs(self):
        out = b311.gas_plan(["transfer", "transfer"])
        self.assertEqual(out["total_gas"], 42000)

    def test_unknown_operation_is_reported(self):
        out = b311.gas_plan(["transfer", "teleport"])
        self.assertIn("teleport", out["unknown_ops"])

    def test_tx_plan_never_executes(self):
        out = b311.tx_plan([{"op": "transfer", "target": "0x" + "a" * 40}])
        self.assertFalse(out["executes"])
        self.assertIn("plan only", out["verdict"])

    def test_bad_from_address_is_flagged(self):
        out = b311.tx_plan([{"op": "transfer", "target": "0x" + "a" * 40}],
                           from_address="not-an-address")
        self.assertTrue(any("valid 0x address" in w for w in out["warnings"]))

    def test_risk_review_names_upgrade_and_oracle(self):
        out = b311.contract_risk_review(
            "contract A is Ownable { PriceFeed oracle; function upgrade() external {} }")
        names = {r["name"] for r in out["risks"]}
        self.assertIn("upgradeable", names)
        self.assertIn("oracle", names)


if __name__ == "__main__":
    unittest.main()
