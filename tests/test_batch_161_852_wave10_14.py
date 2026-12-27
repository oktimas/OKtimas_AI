"""Tests for Hassan's third list, waves 10-14 (#611-#852) — the tail.

Async runtimes, SAT solvers, HPC/GPU scheduling, training pipelines, carbon,
compliance, security tooling, adversarial-ML defence, NLP extraction, model
tooling, PDF/document, robotics, FEM/chemistry, astronomy, flight/marine,
weather/climate and geospatial standards.

Proved here:
  * the curated table covers exactly the repos the list still had open
  * every curated repo has a manifest row, a module and a registry tool
  * the six new vocabularies resolve and never steal an existing op name
    (`watch_plan` already belonged to feed-monitor, hence `file_watch_plan`)
  * every op runs on real input with real values
  * the maths that matters: GIL-aware concurrency choice, SAT phase-transition
    regimes, region carbon intensities, OSCAL shape, model-file load risk

Run: python scripts/run_tests.py tests.test_batch_161_852_wave10_14
"""
from __future__ import annotations

import importlib
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import batch611_impl as b611  # noqa: E402
from brain import batch_specs_161_852 as all_specs  # noqa: E402
from brain import domains_611_852 as domains  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import specs_611_852 as specs  # noqa: E402
from brain import tool_registry  # noqa: E402
from brain import user_batch_161_852 as ub  # noqa: E402

TAIL_NUMS = list(range(611, 853))


def _manifest() -> list:
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "brain", "data", "empire_specs.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class CoverageTests(unittest.TestCase):
    def test_curated_numbers_are_inside_the_tail(self):
        self.assertTrue(set(specs.covered_numbers()) <= set(TAIL_NUMS))

    def test_third_list_is_fully_covered(self):
        """689 of 692 are manifest rows; the 3 exceptions are bridged elsewhere."""
        by_num = ub.by_num()
        rows = _manifest()
        have = {str(r.get("slug", "")).lower() for r in rows}
        missing = [n for n in by_num
                   if by_num[n]["slug_lower"] not in have]
        self.assertEqual(sorted(missing), [231, 296, 495],
                         "unexpected uncovered repos: %s" % missing)

    def test_every_curated_slug_is_in_the_users_list(self):
        by_num = ub.by_num()
        for num in specs.covered_numbers():
            self.assertIn(num, by_num, "curated %d is not in the list" % num)


class VocabularyTests(unittest.TestCase):
    def test_new_ops_resolve(self):
        for op in domains.OP_IMPL:
            self.assertIsNotNone(er.impl_for(op), "unresolvable op %r" % op)

    def test_existing_op_names_are_not_stolen(self):
        """feed-monitor owns `watch_plan`; the async domain had to rename."""
        self.assertEqual(er.OP_IMPL["watch_plan"].split(":")[0], "dataweb_impl")
        self.assertEqual(er.OP_IMPL["file_watch_plan"].split(":")[0],
                         "batch611_impl")

    def test_no_positional_collisions(self):
        forbidden = {"spec", "op", "kwargs", "self"}
        for op, params in domains.OP_PARAMS.items():
            self.assertEqual(forbidden & set(params), set(), "op %r collides" % op)


class ManifestTests(unittest.TestCase):
    def test_every_curated_repo_has_module_and_tool(self):
        rows = _manifest()
        by_slug = {str(r.get("slug", "")).lower(): r for r in rows}
        tools = tool_registry.TOOLS
        for num in specs.covered_numbers():
            slug = ub.by_num()[num]["slug"]
            self.assertIn(slug.lower(), by_slug, "no row for %s" % slug)
            ident = er.slug_of(by_slug[slug.lower()])
            module = importlib.import_module("brain.empire_%s_integration" % ident)
            demo = getattr(module, "%s_run" % ident)("demo")
            self.assertTrue(demo.get("ok"), "%s demo failed: %r" % (slug, demo))
            self.assertIn("empire_" + ident, tools)


class AsyncTests(unittest.TestCase):
    def test_io_heavy_picks_asyncio(self):
        out = b611.concurrency_plan(1000, 900, 100, 8)
        self.assertIn("asyncio", out["model"])

    def test_cpu_heavy_picks_process_pool(self):
        out = b611.concurrency_plan(1000, 50, 950, 8)
        self.assertIn("process pool", out["model"])

    def test_progress_eta_math(self):
        out = b611.progress_plan(100000, 500)
        self.assertAlmostEqual(out["estimated_seconds"], 200.0, places=1)

    def test_progress_updates_are_throttled(self):
        out = b611.progress_plan(1000000, 10)
        self.assertGreater(out["update_every_items"], 1)

    def test_watch_debounce_defaults(self):
        out = b611.file_watch_plan(["src/"])
        self.assertEqual(out["debounce_ms"], 250)


class SatTests(unittest.TestCase):
    def test_phase_transition_range(self):
        out = b611.cnf_plan(100000, 450000)
        self.assertEqual(out["ratio"], 4.5)
        self.assertIn("phase transition", out["regime"])

    def test_under_constrained(self):
        out = b611.cnf_plan(1000, 2000)
        self.assertIn("under-constrained", out["regime"])

    def test_unsat_proof_prefers_cadical(self):
        out = b611.solver_pick("sat", 1000, True)
        self.assertEqual(out["recommended"], "CaDiCaL")

    def test_theory_problem_picks_smt(self):
        out = b611.solver_pick("smt", 100, False)
        self.assertIn("cvc5", out["recommended"])

    def test_sat_budget_is_honest_about_hard_instances(self):
        hard = b611.sat_budget(100000, 426000, 4.26)
        easy = b611.sat_budget(100000, 100000, 1.0)
        self.assertGreater(hard["estimated_seconds"], easy["estimated_seconds"])


class CarbonTests(unittest.TestCase):
    def test_region_intensity_ordering(self):
        sweden = b611.carbon_estimate(10, "sweden")["emissions_g_co2e"]
        india = b611.carbon_estimate(10, "india")["emissions_g_co2e"]
        self.assertGreater(india, sweden * 10)

    def test_unknown_region_falls_back_to_world(self):
        out = b611.carbon_estimate(10, "atlantis")
        self.assertEqual(out["region"], "atlantis")
        self.assertGreater(out["emissions_g_co2e"], 0)

    def test_energy_pue_applied(self):
        out = b611.energy_budget(4, 100, 1.2)
        self.assertGreater(out["kwh"], 0)

    def test_impossible_pue_is_flagged(self):
        out = b611.energy_budget(1, 1, 0.5)
        self.assertTrue(out["warnings"])

    def test_recycled_metal_is_far_lower(self):
        primary = b611.lca_plan("aluminium", 1.0, "primary")["emissions_kg_co2e"]
        recycled = b611.lca_plan("aluminium", 1.0, "recycled")["emissions_kg_co2e"]
        self.assertLess(recycled, primary * 0.3)

    def test_unknown_material_rejected(self):
        out = b611.lca_plan("unobtainium", 1.0)
        self.assertFalse(out["ok"])


class ComplianceTests(unittest.TestCase):
    def test_control_map_coverage(self):
        out = b611.control_map("soc2", ["CC6.1", "CC7.2"])
        self.assertEqual(out["implemented"], 2)
        self.assertGreater(out["gaps"], 0)

    def test_unknown_framework_rejected(self):
        out = b611.control_map("made-up", [])
        self.assertFalse(out["ok"])

    def test_audit_plan_check_math(self):
        out = b611.audit_plan(["a", "b"], ["s1", "s2", "s3"])
        self.assertEqual(out["total_checks"], 6)

    def test_audit_rule_skipped_is_failure(self):
        out = b611.audit_plan(["a"], ["s"])
        self.assertTrue(any("skipped" in r for r in out["rules"]))

    def test_oscal_requires_uuid(self):
        out = b611.oscal_check({"catalog": {"metadata": {}}})
        self.assertTrue(any("uuid" in p for p in out["problems"]))

    def test_oscal_valid_shape(self):
        out = b611.oscal_check({"catalog": {"uuid": "abc", "metadata": {}}})
        self.assertEqual(out["problems"], [])

    def test_oscal_unknown_root(self):
        out = b611.oscal_check({"not_oscal": {}})
        self.assertTrue(out["problems"])


class AdversarialTests(unittest.TestCase):
    def test_attack_plan_is_defensive_only(self):
        out = b611.attack_plan("our staging bot", "prompt-injection", 4)
        rules = " ".join(out["hard_rules"])
        self.assertIn("authorised", rules)
        self.assertIn("no live exploit", rules)

    def test_unknown_goal_rejected(self):
        out = b611.attack_plan("x", "burn the datacentre", 1)
        self.assertFalse(out["ok"])

    def test_robustness_grades_by_worst_attack(self):
        out = b611.robustness_check(
            "bot", [{"name": "inj", "success": 0.7},
                    {"name": "jail", "success": 0.1}])
        self.assertEqual(out["grade"], "unacceptable")

    def test_robustness_good_case(self):
        out = b611.robustness_check("bot", [{"name": "inj", "success": 0.01}])
        self.assertEqual(out["grade"], "good")

    def test_pickle_is_high_risk(self):
        out = b611.model_scan_plan("pickle", 300, False)
        self.assertTrue(out["executes_on_load"])
        self.assertIn("high risk", out["verdict"])

    def test_safetensors_is_low_risk(self):
        out = b611.model_scan_plan("safetensors", 300, False)
        self.assertFalse(out["executes_on_load"])
        self.assertIn("low risk", out["verdict"])

    def test_trusted_source_softens_the_verdict(self):
        untrusted = b611.model_scan_plan("pt", 100, False)["verdict"]
        trusted = b611.model_scan_plan("pt", 100, True)["verdict"]
        self.assertNotEqual(untrusted, trusted)


class NavigationTests(unittest.TestCase):
    def test_flight_physics_steps(self):
        out = b611.flight_sim_plan("c172x", 1, 5)
        self.assertEqual(out["physics_steps"], 3600)

    def test_high_wind_warns(self):
        out = b611.flight_sim_plan("c172x", 10, 40)
        self.assertTrue(out["warnings"])

    def test_track_volume_math(self):
        out = b611.track_plan(10, 1, 60)
        self.assertEqual(out["total_messages"], 600)

    def test_route_duration_math(self):
        out = b611.route_budget(120, 8, 12)
        self.assertAlmostEqual(out["duration_hours"], 15.0, places=1)
        self.assertAlmostEqual(out["fuel_used"], 180.0, places=1)


if __name__ == "__main__":
    unittest.main()
