"""Continuous-benchmarking CI gate tests — offline, deterministic."""
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from benchmarks.core import ci  # noqa: E402

SEASON = "core216-2026-12-05"


def run(agent, cat, score, passed, season=SEASON):
    return {"agent": agent, "category": cat, "score": score,
            "passed": passed, "season": season}


class CiScoreTests(unittest.TestCase):
    def test_scores_from_runs_and_report_agree(self):
        runs = [run("a", "coding", 1.0, True), run("a", "coding", 0.0, False),
                run("a", "safety", 1.0, True)]
        scores = ci.scores_from_runs(runs)
        self.assertEqual(scores["a"]["ALL"]["runs"], 3)
        self.assertEqual(scores["a"]["ALL"]["pass_rate"], 0.6667)
        self.assertEqual(scores["a"]["coding"]["mean"], 0.5)
        report = {"agents": {"a": {"per_category": {
            "ALL": {"mean": 0.6667, "pass_rate": 0.6667, "runs": 3},
            "coding": {"mean": 0.5, "pass_rate": 0.5, "runs": 2},
            "safety": {"mean": 1.0, "pass_rate": 1.0, "runs": 1}}}}}
        self.assertEqual(ci.scores_from_report(report)["a"]["ALL"]["runs"], 3)

    def test_season_filter_excludes_legacy_runs(self):
        runs = [run("a", "coding", 1.0, True), run("a", "coding", 0.0, False, season="old")]
        filtered = ci.filter_runs(runs, SEASON)
        self.assertEqual(len(filtered), 1)
        self.assertTrue(filtered[0]["passed"])
        self.assertEqual(len(ci.filter_runs(runs, "")), 2)


class CiRegressionTests(unittest.TestCase):
    def setUp(self):
        self.base = ci.scores_from_runs([
            run("oktimas", "coding", 1.0, True), run("oktimas", "coding", 1.0, True),
            run("oktimas", "safety", 1.0, True), run("oktimas", "safety", 1.0, True),
        ])

    def test_drop_at_threshold_is_regression(self):
        cur = ci.scores_from_runs([
            run("oktimas", "coding", 1.0, True), run("oktimas", "coding", 0.0, False),
            run("oktimas", "safety", 1.0, True), run("oktimas", "safety", 1.0, True),
        ])
        alerts = ci.compare(self.base, cur, drop_pp=0.05)
        cats = {a["category"]: a for a in alerts}
        self.assertIn("coding", cats)
        self.assertEqual(cats["coding"]["delta_pp"], -50.0)
        self.assertEqual(cats["coding"]["severity"], "regression")
        # safety unchanged -> no alert
        self.assertNotIn("safety", cats)

    def test_drop_below_threshold_is_not_alert(self):
        cur = ci.scores_from_runs([
            run("oktimas", "coding", 1.0, True), run("oktimas", "coding", 1.0, True),
            run("oktimas", "safety", 1.0, True), run("oktimas", "safety", 1.0, True),
        ])
        self.assertEqual(ci.compare(self.base, cur, drop_pp=0.05), [])

    def test_evaluate_runs_sanity_and_regression(self):
        runs = [
            run("fixture-perfect", "coding", 1.0, True),
            run("slacker-baseline", "coding", 0.0, False),
            run("oktimas", "coding", 0.0, False),
        ]
        out = ci.evaluate(runs, baseline=self.base, season=SEASON)
        self.assertFalse(out["ok"])
        kinds = {a["severity"] for a in out["alerts"]}
        self.assertIn("regression", kinds)
        self.assertEqual(out["runs"], 3)


class CiSanityTests(unittest.TestCase):
    def test_fixture_failure_is_engine_bug(self):
        runs = [run("fixture-perfect", "coding", 0.0, False)]
        alerts = ci.sanity_alerts(ci.scores_from_runs(runs))
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["severity"], "engine-bug")
        self.assertEqual(alerts[0]["agent"], "fixture-perfect")

    def test_slacker_pass_is_engine_bug(self):
        runs = [run("slacker-baseline", "coding", 1.0, True)]
        alerts = ci.sanity_alerts(ci.scores_from_runs(runs))
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["agent"], "slacker-baseline")

    def test_clean_sanity_no_alerts(self):
        runs = [run("fixture-perfect", "coding", 1.0, True),
                run("slacker-baseline", "coding", 0.0, False)]
        self.assertEqual(ci.sanity_alerts(ci.scores_from_runs(runs)), [])


class CiBaselineTests(unittest.TestCase):
    def test_roundtrip(self):
        scores = ci.scores_from_runs([run("a", "coding", 1.0, True)])
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "baseline.json")
            ci.save_baseline(path, scores, SEASON)
            loaded = ci.load_baseline(path)
            self.assertEqual(loaded, scores)
            self.assertEqual(ci.load_baseline(os.path.join(tmp, "missing.json")), {})


if __name__ == "__main__":
    unittest.main()
