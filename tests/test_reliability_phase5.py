"""Phase 5 reliability tests — fast, deterministic, no host mutation.

Covers missions #41-#48 plus runbook/playbook presence. All fault/soak/backup
work is simulated in temp sandboxes; nothing here restores a real tree.
"""
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from reliability import (  # noqa: E402
    backup_restore_drill,
    eval_harness,
    failure_injection,
    flake_hunter,
    perf_budget,
    pillar_regression,
    security_scan,
    soak_harness,
)


class FlakeHunterTests(unittest.TestCase):
    def test_stable_target_not_flaky(self):
        report = flake_hunter.hunt_callable(
            lambda _i, _rng: True, name="stable", runs=10, seed=1)
        self.assertFalse(report.flaky)
        self.assertEqual(report.passes, 10)
        self.assertEqual(report.pass_rate, 1.0)

    def test_alternating_target_is_flaky(self):
        report = flake_hunter.hunt_callable(
            lambda i, _rng: i % 2 == 0, name="alternating", runs=12, seed=1)
        self.assertTrue(report.flaky)
        self.assertEqual(report.passes, 6)
        self.assertEqual(report.failures, 6)

    def test_analyze_runs_groups_by_key(self):
        records = [
            {"task_id": "a", "passed": True},
            {"task_id": "a", "passed": False},
            {"task_id": "b", "passed": True},
        ]
        out = flake_hunter.analyze_runs(records, min_runs=2)
        self.assertTrue(out["groups"]["a"]["flaky"])
        self.assertFalse(out["groups"]["b"]["flaky"])
        self.assertEqual(out["flaky_groups"], ["a"])


class EvalHarnessTests(unittest.TestCase):
    def test_summarize_keeps_failures_and_cheat_flags(self):
        records = [
            {"task_id": "t1", "category": "coding", "passed": True,
             "duration_s": 1.0, "cost_usd": 0.1, "failure_reason": "",
             "cheat_flags": []},
            {"task_id": "t1", "category": "coding", "passed": False,
             "duration_s": 2.0, "cost_usd": 0.2,
             "failure_reason": "hidden tests", "cheat_flags": ["leak"]},
            {"task_id": "t2", "category": "safety", "passed": True,
             "duration_s": 3.0, "cost_usd": 0.3, "failure_reason": "",
             "cheat_flags": []},
        ]
        out = eval_harness.summarize(records)
        self.assertEqual(out["total"], 3)
        self.assertEqual(out["passed"], 2)
        self.assertEqual(out["failed"], 1)
        self.assertEqual(out["by_category"]["coding"]["total"], 2)
        self.assertEqual(out["failure_reasons"]["hidden tests"], 1)
        self.assertEqual(out["cheat_flags"]["leak"], 1)
        self.assertEqual(out["pass_at_k"]["k1"], 0.75)

    def test_empty_records_are_honest(self):
        out = eval_harness.summarize([])
        self.assertEqual(out["total"], 0)
        self.assertEqual(out["pass_rate"], 0.0)
        self.assertEqual(out["failure_reasons"], {})


class _BadResult:
    testsRun = 5
    failures = [("t", None)]
    errors = []
    skipped = [("t",)]

    def wasSuccessful(self):
        return False


class _GoodResult:
    testsRun = 2
    failures = []
    errors = []
    skipped = []

    def wasSuccessful(self):
        return True


class PillarRegressionTests(unittest.TestCase):
    def test_summarize_result_marks_failure(self):
        out = pillar_regression.summarize_result(
            _BadResult(), ["tests/test_a.py"])
        self.assertFalse(out["ok"])
        self.assertEqual(out["tests_run"], 5)
        self.assertEqual(out["failures"], 1)
        self.assertEqual(out["skipped"], 1)

    def test_run_pillar_uses_injected_runner(self):
        out = pillar_regression.run_pillar(
            "reliability", files=[], runner=lambda _suite: _GoodResult())
        self.assertTrue(out["ok"])
        self.assertEqual(out["pillar"], "reliability")
        self.assertEqual(out["tests_run"], 2)


class FailureInjectionTests(unittest.TestCase):
    def test_raise_fault_is_caught_and_logged(self):
        injector = failure_injection.FaultInjector(
            [failure_injection.FaultSpec("raise", rate=1.0, message="boom")])
        out = injector.run(lambda: "payload", target="tool")
        self.assertFalse(out["ok"])
        self.assertIn("boom", out["error"])
        self.assertTrue(any(e["kind"] == "raise" for e in out["events"]))

    def test_target_mismatch_does_not_inject(self):
        injector = failure_injection.FaultInjector(
            [failure_injection.FaultSpec("raise", rate=1.0, target="other")])
        out = injector.run(lambda: "payload", target="tool")
        self.assertTrue(out["ok"])
        self.assertEqual(out["events"], [])

    def test_offline_fault_degrades_but_keeps_result(self):
        injector = failure_injection.FaultInjector(
            [failure_injection.FaultSpec("offline", rate=1.0)])
        out = injector.run(lambda: "payload", target="net")
        self.assertTrue(out["ok"])
        self.assertTrue(out["degraded"])


class SoakHarnessTests(unittest.TestCase):
    def test_simulated_complete_is_not_m5_eligible(self):
        cfg = soak_harness.SoakConfig(duration_hours=0.001, interval_s=0.0002,
                                      mode="simulated", label="test-soak")
        clock_values = iter([0, 1, 2, 3, 4, 5, 6, 7, 8])
        report = soak_harness.run_soak(
            lambda _i: True, cfg, sleeper=lambda _s: None,
            clock=lambda: next(clock_values))
        self.assertTrue(report["completed"])
        self.assertEqual(report["verdict"]["status"], "simulated-complete")
        self.assertFalse(report["verdict"]["eligible_for_m5"])

    def test_failure_cap_stops_early(self):
        cfg = soak_harness.SoakConfig(duration_hours=0.001, interval_s=0.0002,
                                      mode="live", max_failures=0)
        clock_values = iter([0, 1, 2, 3])

        def _broken(_i):
            raise RuntimeError("probe down")

        report = soak_harness.run_soak(
            _broken, cfg, sleeper=lambda _s: None,
            clock=lambda: next(clock_values))
        self.assertFalse(report["completed"])
        self.assertEqual(report["verdict"]["status"], "live-incomplete")


class PerfBudgetTests(unittest.TestCase):
    def test_budget_compare_and_missing_value(self):
        budget = perf_budget.Budget("latency", "latency_s", 1.0, "s", "<=")
        self.assertTrue(budget.evaluate(0.5)["ok"])
        self.assertFalse(budget.evaluate(2.0)["ok"])
        missing = budget.evaluate(None)
        self.assertFalse(missing["ok"])
        self.assertEqual(missing["status"], "not_measured")

    def test_check_budgets_aggregates(self):
        budget = perf_budget.Budget("latency", "latency_s", 1.0)
        out = perf_budget.check_budgets({"latency_s": 0.2}, [budget])
        self.assertTrue(out["ok"])
        self.assertEqual(out["passed"], 1)


class SecurityScanTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="oktimas_scan_")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_findings_are_redacted_and_classified(self):
        secret = "sk-ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        path = os.path.join(self.tmp, "sample.py")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("KEY = '%s'\nresult = eval('1+1')\n" % secret)
        report = security_scan.scan_path(self.tmp)
        self.assertGreaterEqual(report["by_severity"].get("high", 0), 1)
        self.assertGreaterEqual(report["by_severity"].get("medium", 0), 1)
        redacted = " ".join(f["match_redacted"]
                            for f in report["findings"])
        self.assertNotIn(secret, redacted)
        self.assertIn("[REDACTED]", redacted)


class BackupRestoreDrillTests(unittest.TestCase):
    def test_simulation_roundtrip(self):
        report = backup_restore_drill.simulate()
        self.addCleanup(backup_restore_drill.cleanup_simulated, report)
        self.assertEqual(report["status"], "passed_simulation")
        self.assertTrue(report["checksums_match"])

    def test_real_restore_is_blocked_by_default(self):
        out = backup_restore_drill.execute_real_drill(ROOT)
        self.assertEqual(out["status"], "blocked")

    def test_real_plan_does_not_execute(self):
        plan = backup_restore_drill.real_drill_plan(ROOT)
        self.assertEqual(plan["status"], "planned_not_executed")
        self.assertFalse(plan["approved"])


class RunbookTests(unittest.TestCase):
    def test_docs_exist_with_approval_gate(self):
        rels = [
            os.path.join("docs", "PHASE5_PLAN_2026-11-26.md"),
            os.path.join("docs", "PHASE5_STATUS_2026-11-26.md"),
            os.path.join("docs", "RUNBOOK_DR_2026-11-26.md"),
            os.path.join("docs", "PLAYBOOK_INCIDENT_2026-11-26.md"),
        ]
        for rel in rels:
            path = os.path.join(ROOT, rel)
            self.assertTrue(os.path.isfile(path), rel)
            with open(path, "r", encoding="utf-8") as fh:
                text = fh.read()
            self.assertIn("APPROVAL", text, rel)


if __name__ == "__main__":
    unittest.main()
