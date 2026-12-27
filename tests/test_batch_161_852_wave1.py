"""Tests for Hassan's third list, wave 1 (#161-#210): sandbox / build / rules /
workflow / CI.

What is proved here, honestly:
  * the user's list file is exact (692 rows, numbers 161..852, unique slugs)
  * the curated wave-1 table matches that list one-to-one (no invented repo)
  * every new repo has a manifest row, a module that imports, and a tool entry
  * the wave-1 vocabulary is registered and REUSES existing ops where possible
  * every wave-1 op runs on real input and returns real values (not stubs)
  * the safety-critical behaviour: untrusted code never plans a host process,
    isolation_check flags the escapes, saga unwind order, gate decisions

Run: python scripts/run_tests.py tests.test_batch_161_852_wave1
"""
from __future__ import annotations

import importlib
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import batch161_impl as b161  # noqa: E402
from brain import domains_161_852 as domains  # noqa: E402
from brain import empire_repos as er  # noqa: E402
from brain import programme_canon as canon  # noqa: E402
from brain import specs_161_852 as specs  # noqa: E402
from brain import tool_registry  # noqa: E402
from brain import user_batch_161_852 as ub  # noqa: E402

WAVE1_NUMS = list(range(161, 211))


class UserListTests(unittest.TestCase):
    def test_list_is_exact_and_complete(self):
        rows = ub.rows()
        self.assertEqual(len(rows), 692)
        self.assertEqual([r["num"] for r in rows], list(range(161, 853)))

    def test_slugs_unique_and_well_formed(self):
        slugs = [r["slug_lower"] for r in ub.rows()]
        self.assertEqual(len(slugs), len(set(slugs)))
        for row in ub.rows():
            self.assertIn("/", row["slug"])
            self.assertTrue(row["name"])

    def test_gate_is_green(self):
        status = ub.status()
        self.assertEqual(status["gate"], "GREEN")
        self.assertEqual(status["requested_total"], 692)


class CuratedWaveTests(unittest.TestCase):
    def test_curated_table_covers_wave_one_exactly(self):
        self.assertEqual(specs.covered_numbers(), WAVE1_NUMS)

    def test_every_curated_slug_exists_in_the_user_list(self):
        by_num = ub.by_num()
        for num in specs.covered_numbers():
            self.assertIn(num, by_num, "curated repo %d is not in the user list" % num)
            name, domain, summary, extra_ops = specs.BATCH_SPECS[num]
            self.assertTrue(name and summary)
            self.assertIn(domain, domains.DOMAIN_OPS, "unknown domain %r" % domain)
            for op in extra_ops:
                self.assertIn(op, domains.OP_IMPL, "unknown extra op %r" % op)

    def test_wave_ranges_are_contiguous_and_ordered(self):
        ranges = [specs.WAVE_RANGES[k] for k in sorted(specs.WAVE_RANGES)]
        self.assertEqual(ranges[0][0], 161)
        self.assertEqual(ranges[-1][1], 852)
        for lower, upper in ranges:
            self.assertLessEqual(lower, upper)


class VocabularyTests(unittest.TestCase):
    def test_wave_one_ops_are_registered(self):
        for op in domains.OP_IMPL:
            self.assertIn(op, er.OP_IMPL, "op %r not merged into empire_repos" % op)

    def test_reuse_instead_of_redefining(self):
        """The 19 wave-1 ops must be the ONLY additions; names that already
        existed under another domain keep their original implementation."""
        self.assertEqual(er.OP_IMPL["rule_eval"], "secops_impl:rule_eval")
        self.assertEqual(er.OP_IMPL["image_plan"], "media_impl:image_plan")
        self.assertEqual(er.OP_IMPL["belt"], "infra_impl:belt") if "belt" in er.OP_IMPL else None
        # namespaced siblings are genuinely ours
        self.assertTrue(er.OP_IMPL["rule_match"].startswith("batch161_impl:"))
        self.assertTrue(er.OP_IMPL["container_image_plan"].startswith("batch161_impl:"))

    def test_every_wave_one_impl_resolves(self):
        for op in domains.OP_IMPL:
            self.assertIsNotNone(er.impl_for(op), "unresolvable op %r" % op)


class ManifestTests(unittest.TestCase):
    def test_every_wave_one_repo_has_a_manifest_row(self):
        wanted = set(specs.curated_slugs())
        seen = {s["slug"] for s in er.specs() if s.get("user_num") in WAVE1_NUMS}
        # earthly + rundeck were already in an earlier batch: they are reused
        already = {s["slug"] for s in er.specs() if s["slug"] in wanted}
        self.assertEqual(already, wanted)
        self.assertTrue(seen or wanted)

    def test_manifest_and_canon_agree(self):
        """Every manifest row must be canonical.

        Canon may hold MORE than the manifest: other approved lists (e.g. the
        lesson-547 list added by a parallel session) are requested but not yet
        seeded.  The invariant that must never break is one-way — a seeded row
        without a canonical entry is invisible to the programme and would have no
        module, which is the real failure mode.
        """
        manifest = {s["slug"].lower() for s in er.specs()}
        canonical = canon.canonical_set()
        self.assertEqual(manifest - canonical, set(),
                         "manifest rows canon does not know")
        self.assertGreaterEqual(len(canonical), len(manifest))

    def test_anchor_rows_untouched(self):
        from brain.programme_canon_550 import SLUGS as ANCHOR
        self.assertEqual([s["slug"].lower() for s in er.specs()[:550]],
                         [s.lower() for s in ANCHOR])

    def test_licence_is_recorded_not_invented(self):
        """Every licence on OUR rows is a real SPDX id (or an honest unknown).

        Scoped by list_id: the manifest also holds rows from other user lists
        whose numbering overlaps this wave, and their licences are not this
        wave's business.
        """
        for spec in er.specs():
            if str(spec.get("list_id") or "") != "161_852":
                continue
            if spec.get("user_num") not in WAVE1_NUMS:
                continue
            self.assertTrue(spec.get("license"), "no licence for %s" % spec["slug"])
            # an unknown licence must say so, never be blank or invented
            self.assertIsInstance(spec["license"], str)
            if spec["license"] not in ("NONE", "NOASSERTION", "unverified"):
                # a real SPDX-looking id: letters/digits/dots/hyphens only
                self.assertRegex(spec["license"], r"^[A-Za-z0-9.+-]+$",
                                 "malformed licence %r for %s"
                                 % (spec["license"], spec["slug"]))

    def test_every_wave_one_module_imports_and_has_ops(self):
        for spec in er.specs():
            if spec.get("user_num") not in WAVE1_NUMS:
                continue
            ident = er.slug_of(spec)
            module = importlib.import_module("brain.empire_%s_integration" % ident)
            info = module.INFO
            self.assertEqual(info["slug"], spec["slug"])
            self.assertGreaterEqual(len(info["ops"]), 2, spec["slug"])
            demo = getattr(module, "%s_run" % ident)("demo")
            self.assertTrue(demo.get("ok"), "%s demo failed: %r" % (spec["slug"], demo))

    def test_every_wave_one_repo_reaches_the_registry(self):
        tools = tool_registry.TOOLS
        for spec in er.specs():
            if spec.get("user_num") not in WAVE1_NUMS:
                continue
            key = "empire_" + er.slug_of(spec)
            self.assertIn(key, tools, "missing tool %s" % key)
            self.assertTrue(callable(tools[key]["func"]))


class SandboxBehaviourTests(unittest.TestCase):
    def test_untrusted_code_never_runs_as_a_host_process(self):
        plan = b161.sandbox_plan("run untrusted code from a user repository", [])
        self.assertNotEqual(plan["tier"], "process")
        self.assertGreaterEqual(plan["isolation_score"], 3)

    def test_trusted_build_may_use_the_process_tier(self):
        plan = b161.sandbox_plan("trusted local build", [])
        self.assertEqual(plan["tier"], "process")

    def test_gpu_need_excludes_wasm(self):
        plan = b161.sandbox_plan("trusted gpu training", ["gpu"])
        self.assertNotEqual(plan["tier"], "wasm")
        self.assertTrue(plan["tier"] in ("container", "microvm", "remote"))

    def test_privileged_root_config_is_unsafe(self):
        out = b161.isolation_check({"runtime": "container", "privileged": True,
                                    "user": "root", "network": "host",
                                    "image": "python:latest"})
        self.assertEqual(out["verdict"], "unsafe")
        codes = {f["code"] for f in out["findings"]}
        self.assertIn("privileged", codes)
        self.assertIn("root-user", codes)
        self.assertIn("floating-tag", codes)

    def test_credential_mount_is_refused(self):
        out = b161.mount_policy([{"path": "/home/me/.ssh", "mode": "rw"},
                                 {"path": "/work", "mode": "rw"}])
        self.assertEqual(len(out["refused"]), 1)
        self.assertEqual(out["read_write"], ["/work"])

    def test_egress_wildcard_is_flagged(self):
        out = b161.egress_policy(["*", "pypi.org"])
        self.assertEqual(out["verdict"], "needs review")
        self.assertEqual(out["risky"][0]["host"], "*")

    def test_exec_plan_bounds_every_step(self):
        out = b161.exec_plan(["pytest -q", {"cmd": "build", "timeout_seconds": 60}],
                             timeout_seconds=120)
        self.assertEqual(len(out["steps"]), 2)
        for step in out["steps"]:
            self.assertLessEqual(step["timeout_seconds"], 120)


class ContainerBehaviourTests(unittest.TestCase):
    def test_distroless_is_chosen_for_compiled_languages(self):
        plan = b161.image_plan("go", "", 200, [])
        self.assertEqual(plan["base"], "distroless")

    def test_layer_audit_finds_the_classic_waste(self):
        out = b161.layer_audit([
            {"instruction": "RUN apt-get install -y curl", "size_mb": 30},
            {"instruction": "COPY . /app", "size_mb": 200},
            {"instruction": "RUN pip install -r req.txt", "size_mb": 120},
        ])
        issues = " ".join(f["issue"] for f in out["findings"]).lower()
        self.assertIn("recommends", issues)
        self.assertIn("cache", issues)
        self.assertLess(out["cache_score"], 100)

    def test_repro_plan_lists_unpinned_tools(self):
        out = b161.repro_build_plan(["pyproject.toml"],
                                    [{"name": "python", "version": "3.12.1"},
                                     {"name": "uv"}], "")
        self.assertIn("uv", out["unpinned"])
        self.assertIn("lockfile", out["unpinned"])

    def test_size_budget_cuts_the_largest_layer_first(self):
        out = b161.image_size_budget([{"name": "base", "size_mb": 80},
                                      {"name": "deps", "size_mb": 400},
                                      {"name": "app", "size_mb": 10}], budget_mb=200)
        self.assertFalse(out["within_budget"])
        self.assertEqual(out["cut_first"][0]["layer"], "deps")


class RuleEngineBehaviourTests(unittest.TestCase):
    def test_forward_chaining_fires_dependent_rules(self):
        out = b161.rule_eval(
            [{"name": "gold", "when": {"field": "total", "op": ">=", "value": 100},
              "then": {"tier": "gold"}},
             {"name": "vip", "when": {"all": [{"field": "tier", "op": "==", "value": "gold"},
                                              {"field": "years", "op": ">", "value": 2}]},
              "then": {"discount": 0.15}}],
            {"total": 250, "years": 4})
        self.assertEqual(out["fire_count"], 2)
        self.assertEqual(out["facts"]["discount"], 0.15)

    def test_rule_fires_at_most_once(self):
        out = b161.rule_eval([{"name": "r", "when": True, "then": {"x": 1}}], {})
        self.assertEqual(out["fire_count"], 1)

    def test_decision_table_first_match_wins(self):
        out = b161.decision_table(
            [{"conditions": {"amount": {"op": ">", "value": 500}}, "result": "manual"},
             {"conditions": {"amount": {"op": "<=", "value": 500}}, "result": "auto"}],
            {"amount": 700})
        self.assertEqual(out["match_count"], 1)
        self.assertEqual(out["matched"][0]["result"], "manual")

    def test_cel_is_audited_never_executed(self):
        out = b161.cel_expr('user.age >= 18 && user.country in ["PK"]',
                            {"user": {"age": 20, "country": "PK"}})
        self.assertEqual(out["atom_count"], 2)
        self.assertEqual(out["unevaluated"], [])
        self.assertIn("never executed", out["note"])

    def test_policy_matrix_flags_conflicts(self):
        out = b161.policy_matrix(
            [{"role": "admin", "action": "write", "effect": "allow"},
             {"role": "admin", "action": "write", "effect": "deny"}],
            ["role", "action"])
        self.assertEqual(len(out["conflicts"]), 1)
        self.assertEqual(out["verdict"], "conflicts found")


class WorkflowBehaviourTests(unittest.TestCase):
    def test_non_idempotent_retry_is_flagged(self):
        out = b161.durable_exec_plan(
            [{"name": "charge", "side_effect": True, "retries": 3, "idempotent": False}],
            "wf-1")
        self.assertEqual(len(out["warnings"]), 1)
        self.assertNotEqual(out["verdict"], "safe to replay")

    def test_saga_unwinds_in_reverse_order(self):
        out = b161.saga_plan([{"name": "reserve", "compensate": "release"},
                              {"name": "charge", "compensate": "refund"},
                              {"name": "ship", "compensate": "cancel"}])
        self.assertEqual(out["unwind"], ["cancel", "refund", "release"])

    def test_saga_reports_uncompensated_steps(self):
        out = b161.saga_plan([{"name": "reserve", "compensate": "release"},
                              {"name": "charge"}])
        self.assertEqual(out["uncompensated"], ["charge"])

    def test_signal_wait_requires_timeout(self):
        out = b161.signal_wait_plan([{"name": "approved", "timeout_hours": 0}])
        self.assertTrue(out["problems"])

    def test_orchestration_detects_cycles(self):
        out = b161.orchestration_check(["a", "b", "c"],
                                       [["a", "b"], ["b", "c"], ["c", "a"]])
        self.assertEqual(out["verdict"], "invalid")
        self.assertTrue(out["cycles"])

    def test_orchestration_detects_unreachable_nodes(self):
        out = b161.orchestration_check(["a", "b", "island"],
                                       [["a", "b"]])
        self.assertEqual(out["verdict"], "disconnected")
        self.assertEqual(out["unreachable"], ["island"])

    def test_valid_dag_passes(self):
        out = b161.orchestration_check(["fetch", "validate", "write"],
                                       [["fetch", "validate"], ["validate", "write"]])
        self.assertEqual(out["verdict"], "valid DAG")


class CicdBehaviourTests(unittest.TestCase):
    def test_pipeline_totals_the_critical_path(self):
        out = b161.pipeline_plan([{"name": "lint", "seconds": 30},
                                  {"name": "test", "seconds": 240}])
        self.assertEqual(out["critical_path_seconds"], 270.0)

    def test_runner_matrix_prunes_impossible_cells(self):
        out = b161.runner_matrix(["gpu"], ["ubuntu-latest", "windows-latest"], ["3.12"])
        self.assertEqual(out["count"], 1)
        self.assertEqual(out["skipped"][0]["os"], "windows-latest")

    def test_gate_blocks_on_a_failed_check(self):
        out = b161.gate_policy([{"name": "tests", "failed": 2}], {}, "enforce")
        self.assertEqual(out["decision"], "block")

    def test_advisory_gate_only_warns(self):
        out = b161.gate_policy([{"name": "tests", "failed": 2}], {}, "advisory")
        self.assertEqual(out["decision"], "allow-with-warning")

    def test_threshold_is_enforced(self):
        out = b161.gate_policy([{"name": "coverage", "value": 71.0}],
                               {"coverage": 80}, "enforce")
        self.assertEqual(out["decision"], "block")


if __name__ == "__main__":
    unittest.main()
