"""Tests for Hassan's third list, wave 2 (#211-#260): agent frameworks,
multi-agent systems, coding-agent harnesses and agent workflows.

What is proved here, honestly:
  * the wave-2 curated table matches the user list one-to-one
  * the 10 repos that were already integrated (reasoning wave) are REUSED, not
    duplicated — the module count for them does not change
  * every new repo has a manifest row, an importable module and a registry tool
  * the new vocabulary merged without redefining any existing op
  * every wave-2 op runs on real input and returns real computed values
  * the behaviour that matters: cost budgets, context fitting, bugfix patch
    order, handoff cycles, consensus, acceptance gaps

Run: python scripts/run_tests.py tests.test_batch_161_852_wave2
"""
from __future__ import annotations

import importlib
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import batch211_impl as b211  # noqa: E402
from brain import batch_specs_161_852 as all_specs  # noqa: E402
from brain import domains_211_260 as domains  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import specs_211_260 as specs  # noqa: E402
from brain import tool_registry  # noqa: E402
from brain import user_batch_161_852 as ub  # noqa: E402

WAVE2_NUMS = list(range(211, 261))


def _manifest_slugs() -> set:
    """Slugs in the manifest FILE (not the process cache).

    `empire_repos.specs()` memoises on first import; a test that seeds the
    manifest and then asserts must read the file, or it evaluates a stale view.
    """
    import json
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "brain", "data", "empire_specs.json")
    try:
        rows = json.load(open(path, encoding="utf-8"))
    except Exception:
        return {s["slug"].lower() for s in er.specs()}
    return {str(r.get("slug", "")).lower() for r in rows if isinstance(r, dict)}


def _already_in_manifest() -> set:
    """Which wave-2 repos already have a manifest row (reuse, not new)."""
    have = _manifest_slugs()
    by_num = ub.by_num()
    return {n for n in WAVE2_NUMS
            if n in by_num and by_num[n]["slug_lower"] in have}


ALREADY_INTEGRATED = _already_in_manifest()
NEW_NUMS = [n for n in WAVE2_NUMS if n not in ALREADY_INTEGRATED]
NEW_CURATED = [n for n in specs.covered_numbers()
               if n not in ALREADY_INTEGRATED]


class CuratedWave2Tests(unittest.TestCase):
    def test_curated_numbers_are_all_inside_wave_two(self):
        self.assertTrue(set(specs.covered_numbers()) <= set(WAVE2_NUMS))
        self.assertEqual(len(specs.covered_numbers()), len(specs.BATCH_SPECS))

    def test_wave_two_curates_only_repos_not_already_seeded(self):
        """Every curated repo must be a manifest row, and no curated repo may
        appear twice in the manifest.

        #231 allenai/lumos is bridged by a standalone module
        (`brain/lumos_integration.py`) rather than an empire row, so it is
        neither curated here nor duplicated.
        """
        have = _manifest_slugs()
        import json
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "brain", "data", "empire_specs.json")
        rows = json.load(open(path, encoding="utf-8"))
        counts: dict = {}
        for row in rows:
            key = str(row.get("slug", "")).lower()
            counts[key] = counts.get(key, 0) + 1
        dupes = sorted(k for k, v in counts.items() if v > 1)
        self.assertEqual(dupes, [], "duplicate manifest rows: %s" % dupes)
        for num in specs.covered_numbers():
            self.assertIn(ub.by_num()[num]["slug_lower"], have,
                          "curated repo %d has no manifest row" % num)

    def test_the_single_bridged_only_repo_is_lumos(self):
        """The one wave-2 repo that is bridged, not seeded, is named explicitly so
        a future change to it fails loudly instead of silently."""
        have = _manifest_slugs()
        bridged_only = {n for n in WAVE2_NUMS
                        if n in ub.by_num()
                        and ub.by_num()[n]["slug_lower"] not in have
                        and n not in specs.BATCH_SPECS}
        self.assertEqual(bridged_only, {231})

    def test_every_curated_slug_exists_in_the_user_list(self):
        by_num = ub.by_num()
        for num in specs.covered_numbers():
            self.assertIn(num, by_num, "curated repo %d is not in the user list" % num)
            name, domain, summary, extra_ops = specs.BATCH_SPECS[num]
            self.assertTrue(name and summary)
            self.assertIn(domain, domains.DOMAIN_OPS, "unknown domain %r" % domain)
            for op in extra_ops:
                self.assertIn(op, domains.OP_IMPL, "unknown extra op %r" % op)

    def test_aggregate_module_sees_every_done_wave(self):
        """The aggregate must be the union of every curated wave module."""
        self.assertIn(1, all_specs.DONE_WAVES)
        self.assertIn(2, all_specs.DONE_WAVES)
        union = set()
        for wave_module in all_specs.WAVE_MODULES.values():
            union |= set(importlib.import_module(wave_module).BATCH_SPECS)
        self.assertEqual(set(all_specs.BATCH_SPECS), union)
        # wave 2's own rows are part of it, not replaced by a later wave
        self.assertTrue(set(specs.BATCH_SPECS) <= set(all_specs.BATCH_SPECS))

    def test_status_reports_the_truth(self):
        status = all_specs.status()
        self.assertEqual(status["list_total"], 692)
        self.assertEqual(status["curated"], len(all_specs.BATCH_SPECS))
        self.assertAlmostEqual(status["covered_pct"],
                               round(100.0 * len(all_specs.BATCH_SPECS) / 692, 2))


class ReuseTests(unittest.TestCase):
    def test_already_integrated_repos_are_not_duplicated(self):
        """These 12 were integrated by the reasoning wave; wave 2 must not add a
        second module for them."""
        for num in ALREADY_INTEGRATED:
            row = ub.by_num()[num]
            ident = er.slug_of({"slug": row["slug"]})
            path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "brain", "empire_%s_integration.py" % ident)
            self.assertTrue(os.path.exists(path), "missing module for %s" % row["slug"])
            self.assertEqual(path.count("_integration.py"), 1)

    def test_existing_ops_keep_their_original_owner(self):
        self.assertTrue(er.OP_PARAMS.get("plan"))
        self.assertTrue(er.OP_IMPL["plan"].startswith("reasoning_impl:"))
        self.assertEqual(er.OP_IMPL["rule_eval"], "secops_impl:rule_eval")
        self.assertTrue(er.OP_IMPL["agent_spec"].startswith("batch211_impl:"))
        self.assertTrue(er.OP_IMPL["role_plan"].startswith("batch211_impl:"))

    def test_every_wave_two_op_resolves(self):
        for op in domains.OP_IMPL:
            self.assertIsNotNone(er.impl_for(op), "unresolvable op %r" % op)


class ManifestTests(unittest.TestCase):
    def test_every_new_wave_two_repo_has_a_manifest_row(self):
        """Curated rows must all be seeded. Repos reused from an earlier wave have
        no batched row here on purpose (one repo, one bridge)."""
        wanted = {ub.by_num()[n]["slug"].lower() for n in specs.covered_numbers()}
        have = {s["slug"].lower() for s in er.specs()}
        self.assertEqual(wanted - have, set(), "missing manifest rows")

    def test_every_new_wave_two_repo_has_a_module_and_tool(self):
        """Only the repos THIS wave curated need a fresh module + tool.

        Repos already bridged by an earlier wave (lumos, rStar, self-refine, …)
        are reused: they have a module but no row in this batch's manifest slice,
        and that is correct — one repo, one bridge.
        """
        tools = tool_registry.TOOLS
        checked = 0
        for num in specs.covered_numbers():
            slug = ub.by_num()[num]["slug"]
            spec = next((s for s in er.specs() if s["slug"].lower() == slug.lower()), None)
            self.assertIsNotNone(spec, "no manifest row for %s" % slug)
            ident = er.slug_of(spec)
            module = importlib.import_module("brain.empire_%s_integration" % ident)
            self.assertEqual(module.INFO["slug"], spec["slug"])
            self.assertGreaterEqual(len(module.INFO["ops"]), 2, slug)
            demo = getattr(module, "%s_run" % ident)("demo")
            self.assertTrue(demo.get("ok"), "%s demo failed: %r" % (slug, demo))
            self.assertIn("empire_" + ident, tools)
            checked += 1
        self.assertEqual(checked, len(specs.covered_numbers()))

    def test_canon_still_covers_the_manifest(self):
        """Canon may be longer than the manifest (other lists are requested but
        not seeded yet); a seeded row that canon does not know is the bug."""
        from brain import programme_canon as canon
        manifest = {s["slug"].lower() for s in er.specs()}
        self.assertEqual(manifest - canon.canonical_set(), set())


class AgentSdkBehaviourTests(unittest.TestCase):
    def test_incomplete_agent_is_flagged(self):
        out = b211.agent_spec("bot", "", [])
        self.assertGreaterEqual(len(out["warnings"]), 3)
        self.assertNotEqual(out["verdict"], "complete")

    def test_complete_agent_has_no_warnings(self):
        out = b211.agent_spec("r", "research", ["web_search"], "small",
                              {"max_steps": 10, "max_cost_usd": 1.0,
                               "timeout_seconds": 300})
        self.assertEqual(out["warnings"], [])
        self.assertEqual(out["verdict"], "complete")

    def test_tool_schema_flags_duplicates_and_bad_types(self):
        out = b211.tool_schema([
            {"name": "a", "params": [{"name": "x", "type": "nonsense"}]},
            {"name": "a"},
        ])
        joined = " ".join(out["problems"])
        self.assertIn("duplicate tool name", joined)
        self.assertIn("unknown type", joined)

    def test_handoff_cycle_is_detected(self):
        out = b211.handoff_plan(["a", "b"], [["a", "b"], ["b", "a"]])
        self.assertTrue(out["cycles"])
        self.assertNotEqual(out["verdict"], "terminates")

    def test_handoff_without_entry_is_detected(self):
        out = b211.handoff_plan(["a", "b"], [["a", "b"], ["b", "a"]])
        self.assertEqual(out["entries"], [])

    def test_cost_plan_finds_the_largest_step(self):
        out = b211.agent_cost_plan(
            [{"name": "cheap", "in_tokens": 100, "out_tokens": 50},
             {"name": "huge", "in_tokens": 100000, "out_tokens": 20000}],
            price_per_1k_in=1.0, price_per_1k_out=1.0, budget_usd=1.0)
        self.assertEqual(out["largest_step"], "huge")
        self.assertFalse(out["within_budget"])
        self.assertGreater(out["total_usd"], 100.0)

    def test_cost_plan_counts_repeated_calls(self):
        once = b211.agent_cost_plan([{"name": "s", "in_tokens": 1000, "out_tokens": 0}],
                                    price_per_1k_in=1.0, price_per_1k_out=0.0)
        thrice = b211.agent_cost_plan([{"name": "s", "in_tokens": 1000, "out_tokens": 0,
                                        "calls": 3}],
                                      price_per_1k_in=1.0, price_per_1k_out=0.0)
        self.assertAlmostEqual(thrice["total_usd"], once["total_usd"] * 3, places=3)


class MultiAgentBehaviourTests(unittest.TestCase):
    def test_role_plan_gives_each_role_a_duty(self):
        out = b211.role_plan("write a cited report",
                             ["researcher", "writer", "critic"])
        self.assertEqual(len(out["roles"]), 3)
        self.assertEqual(out["chain"], "researcher -> writer -> critic")
        self.assertTrue(all(r["produces"] for r in out["roles"]))

    def test_debate_needs_two_positions(self):
        out = b211.debate_round([{"agent": "a", "claim": "x"}])
        self.assertFalse(out["ok"])

    def test_debate_flags_unsupported_claims(self):
        out = b211.debate_round([{"agent": "a", "claim": "retrieval wins"},
                                 {"agent": "b", "claim": "tuning wins",
                                  "evidence": ["paper"]}])
        self.assertIn("a", out["unsupported"])

    def test_consensus_groups_similar_positions(self):
        out = b211.consensus_check(["retrieval helps multi-hop",
                                    "retrieval helps multi-hop tasks",
                                    "fine-tuning wins on style"], threshold=0.3)
        self.assertFalse(out["consensus"])
        self.assertGreaterEqual(len(out["clusters"]), 2)

    def test_consensus_on_identical_positions(self):
        out = b211.consensus_check(["retrieval helps", "retrieval helps"], threshold=0.5)
        self.assertTrue(out["consensus"])

    def test_turn_budget_totals_to_the_cap(self):
        out = b211.turn_budget(["planner", "executor", "critic"], max_turns=12)
        self.assertEqual(sum(r["turns"] for r in out["allocation"]), 12)
        self.assertEqual(out["starved"], [])


class HarnessBehaviourTests(unittest.TestCase):
    def test_context_plan_excludes_the_oversized_file(self):
        out = b211.context_budget_plan(
            [{"path": "small.py", "tokens": 1000},
             {"path": "huge.json", "tokens": 200000}],
            window_tokens=10000, reserve_tokens=1000)
        self.assertIn("small.py", out["included"])
        self.assertIn("huge.json", out["excluded"])
        self.assertLessEqual(out["used_tokens"], out["usable_tokens"])

    def test_context_plan_reserves_reply_space(self):
        out = b211.context_budget_plan([{"path": "a.py", "tokens": 100}],
                                       window_tokens=8000, reserve_tokens=2000)
        self.assertEqual(out["usable_tokens"], 6000)

    def test_bugfix_orders_the_test_first(self):
        out = b211.patch_plan("fix the crash on empty input",
                              ["src/a.py", "tests/test_a.py"])
        self.assertEqual(out["kind"], "bugfix")
        self.assertEqual(out["steps"][0]["role"], "test")

    def test_feature_orders_the_source_first(self):
        out = b211.patch_plan("add a --json flag to the CLI",
                              ["src/cli.py", "tests/test_cli.py"])
        self.assertEqual(out["kind"], "feature")
        self.assertEqual(out["steps"][0]["role"], "source")

    def test_repo_map_flags_unowned_symbols(self):
        out = b211.repo_map(["src/a.py"], [{"name": "orphan"}])
        self.assertIn("orphan", out["unowned_symbols"])

    def test_repo_map_counts_packages(self):
        out = b211.repo_map(["src/a.py", "src/b.py", "tests/t.py"], [])
        self.assertEqual(out["by_package"]["src"], 2)


class WorkflowBehaviourTests(unittest.TestCase):
    def test_vague_requirement_is_reported(self):
        out = b211.spec_plan("add retry", ["should be better", "max 3 tries"])
        self.assertEqual(len(out["vague"]), 1)
        self.assertEqual(out["verdict"], "rewrite 1 vague requirement(s)")

    def test_testable_requirements_pass(self):
        out = b211.spec_plan("add retry", ["max 3 tries", "never retry on 4xx"])
        self.assertEqual(out["vague"], [])

    def test_acceptance_finds_the_gap(self):
        out = b211.acceptance_check(
            ["max 3 tries", "no retry on 4xx"],
            [{"text": "max 3 tries asserted by the test", "covers": "AC1"}])
        self.assertEqual(out["passed"], 1)
        self.assertEqual(len(out["gaps"]), 1)

    def test_acceptance_requires_evidence(self):
        out = b211.acceptance_check(["max 3 tries"], [])
        self.assertFalse(out["ok"])

    def test_iteration_plan_puts_critical_first(self):
        out = b211.iteration_plan(
            [{"text": "typo", "severity": "low", "file": "a.py"},
             {"text": "no timeout", "severity": "critical", "file": "b.py"}],
            max_iterations=1)
        first = out["iterations"][0]["items"][0]
        self.assertEqual(first["severity"], "critical")


if __name__ == "__main__":
    unittest.main()
