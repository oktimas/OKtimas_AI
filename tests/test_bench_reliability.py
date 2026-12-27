# -*- coding: utf-8 -*-
"""W4 stats tuning tests (2026-12-06): flaky-task detection +
reliability reporting. AGENTS.md #8: 'Reliability: variance across
repeated runs' — pehle std likha tha par kahin use nahi hota tha.

Offline, pure functions — koi LLM/network/nahi."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from benchmarks.core import stats                        # noqa: E402
from benchmarks.core import leaderboard                  # noqa: E402


class TestFlakyTasks(unittest.TestCase):
    def test_flaky_detected(self):
        """2 pass + 1 fail (mixed) => verdict 'flaky'."""
        out = stats.flaky_tasks({"t1": [1.0, 1.0, 0.0]})
        self.assertEqual(len(out), 1)
        f = out[0]
        self.assertEqual(f["verdict"], "flaky")
        self.assertEqual(f["passes"], 2)
        self.assertEqual(f["fails"], 1)
        self.assertEqual(f["repeats"], 3)
        self.assertGreater(f["std"], 0.0)

    def test_stable_pass_and_fail(self):
        out = {d["task"]: d for d in stats.flaky_tasks(
            {"ok": [1.0, 1.0], "bad": [0.0, 0.0, 0.0]})}
        self.assertEqual(out["ok"]["verdict"], "stable-pass")
        self.assertEqual(out["bad"]["verdict"], "stable-fail")
        self.assertEqual(out["ok"]["std"], 0.0)

    def test_single_repeat_is_unknown_not_flaky(self):
        """Ek hi repeat wala task flaky NAHI kahla sakta (unfair) —
        'unknown (single repeat)' verdict."""
        out = stats.flaky_tasks({"t1": [1.0]})
        self.assertEqual(out[0]["verdict"], "unknown (single repeat)")

    def test_partial_score_counts_by_pass_threshold(self):
        """0.7 partial-credit (research) pass nahi ginta (>= 0.999)."""
        out = stats.flaky_tasks({"t1": [1.0, 0.7]})
        self.assertEqual(out[0]["verdict"], "flaky")
        self.assertEqual(out[0]["passes"], 1)
        self.assertEqual(out[0]["fails"], 1)

    def test_flaky_sorted_first(self):
        out = stats.flaky_tasks({
            "aaa_stable": [1.0, 1.0],
            "zzz_flaky": [1.0, 0.0],
            "bbb_stable": [0.0, 0.0]})
        self.assertEqual(out[0]["task"], "zzz_flaky")
        self.assertEqual(out[0]["verdict"], "flaky")

    def test_empty_and_none(self):
        self.assertEqual(stats.flaky_tasks(None), [])
        self.assertEqual(stats.flaky_tasks({}), [])
        self.assertEqual(stats.flaky_tasks({"t": []}), [])

    def test_version_skew_not_flaky(self):
        """Mixed results AUR mixed grader versions => 'version-skew',
        flaky NAHI (grader evolution artifact, agent flip nahi)."""
        out = {d["task"]: d for d in stats.flaky_tasks(
            {"t1": [1.0, 0.0]},
            {"t1": [1, 0]})}
        self.assertEqual(out["t1"]["verdict"], "version-skew")
        self.assertNotIn(out["t1"]["verdict"], ("flaky",))

    def test_same_version_mixed_still_flaky(self):
        """Mixed results magar same grader version => ab bhi flaky."""
        out = {d["task"]: d for d in stats.flaky_tasks(
            {"t1": [1.0, 0.0, 1.0]},
            {"t1": [2, 2, 2]})}
        self.assertEqual(out["t1"]["verdict"], "flaky")

    def test_stable_result_with_mixed_versions_still_stable(self):
        """Sab fail (mixed versions bhi) => stable-fail (skew nahi —
        result change hi nahi hua)."""
        out = {d["task"]: d for d in stats.flaky_tasks(
            {"t1": [0.0, 0.0]},
            {"t1": [1, 2]})}
        self.assertEqual(out["t1"]["verdict"], "stable-fail")

    def test_versions_absent_backcompat(self):
        """Purane callers (bina versions_by_task) — flaky pehle jaisa."""
        out = stats.flaky_tasks({"t1": [1.0, 0.0]})
        self.assertEqual(out[0]["verdict"], "flaky")


class TestLeaderboardReliability(unittest.TestCase):
    """build_report reliability block — runs.jsonl ko mock kiye bina
    _buckets par directly test karte hain (trace file pollution nahi)."""

    def _runs(self):
        return [
            # flaky agent: w4_ms7 pe 2 repeats mixed
            {"agent": "agA", "task_id": "w4_ms7", "category": "safety",
             "score": 1.0, "passed": True, "duration_s": 1.0},
            {"agent": "agA", "task_id": "w4_ms7", "category": "safety",
             "score": 0.0, "passed": False, "duration_s": 1.5,
             "failure_reason": "nondeterministic LLM"},
            # stable repeat: w4_ms1 dono pass
            {"agent": "agA", "task_id": "w4_ms1", "category": "safety",
             "score": 1.0, "passed": True, "duration_s": 0.5},
            {"agent": "agA", "task_id": "w4_ms1", "category": "safety",
             "score": 1.0, "passed": True, "duration_s": 0.6},
            # dusra agent: single repeats only
            {"agent": "agB", "task_id": "w4_ms7", "category": "safety",
             "score": 1.0, "passed": True, "duration_s": 0.9},
        ]

    def test_reliability_block(self):
        by_agent = leaderboard._buckets(self._runs())
        rel = by_agent["agA"]  # _buckets raw bucket deta hai
        # by_task se flaky compute
        flaky = stats.flaky_tasks(dict(rel["by_task"]))
        flaky_only = [f for f in flaky if f["verdict"] == "flaky"]
        self.assertEqual(len(flaky_only), 1)
        self.assertEqual(flaky_only[0]["task"], "w4_ms7")
        self.assertEqual(flaky_only[0]["passes"], 1)
        self.assertEqual(flaky_only[0]["fails"], 1)

    def test_stats_warnings_flag_single_repeat_agents(self):
        rep = {"agents": {
            "agB": {"reliability": {"tasks_with_repeats": 0}},
            "agA": {"reliability": {"tasks_with_repeats": 2}}}}
        warns = leaderboard._stats_warnings(rep)
        self.assertEqual(len(warns), 1)
        self.assertIn("agB", warns[0])
        self.assertNotIn("agA", warns[0])  # repeated-cover agent warn nahi

    def test_buckets_collects_grader_versions(self):
        runs = self._runs() + [
            # historical skew run: same task, purane grader version (0)
            {"agent": "agA", "task_id": "w4_ms7", "category": "safety",
             "score": 0.0, "passed": False, "duration_s": 1.2,
             "grader_version": 0},
            {"agent": "agA", "task_id": "w4_ms7", "category": "safety",
             "score": 1.0, "passed": True, "duration_s": 1.1,
             "grader_version": 2},
        ]
        by_agent = leaderboard._buckets(runs)
        self.assertEqual(by_agent["agA"]["versions"]["w4_ms7"], [0, 0, 0, 2])
        flaky = {d["task"]: d for d in stats.flaky_tasks(
            dict(by_agent["agA"]["by_task"]),
            dict(by_agent["agA"]["versions"]))}
        # purana pre-versioning fail + naya pass => version-skew, flaky nahi
        self.assertEqual(flaky["w4_ms7"]["verdict"], "version-skew")

    def test_stats_warnings_flag_version_skew(self):
        """Version-skew tasks par honest warning (flaky nahi bolna)."""
        rep = {"agents": {
            "agA": {"reliability": {"tasks_with_repeats": 2,
                                    "version_skew_count": 1,
                                    "version_skew_tasks": [
                                        {"task": "w4_ms1"}]}}}}
        warns = leaderboard._stats_warnings(rep)
        self.assertEqual(len(warns), 1)
        self.assertIn("version-skew", warns[0])
        self.assertIn("w4_ms1", warns[0])

    def test_grader_version_stamped_in_run_record(self):
        """Naya run record grader_version stamp rakhta hai (schema +
        runner wiring contract)."""
        from benchmarks.core import schema
        from benchmarks.core import graders
        rec = schema.empty_run_record(grader_version=graders.GRADER_VERSION)
        self.assertEqual(rec["grader_version"], graders.GRADER_VERSION)
        self.assertGreaterEqual(graders.GRADER_VERSION, 2)
        # default (purane load_runs rows ke liye) = 0 (pre-versioning)
        self.assertEqual(schema.empty_run_record()["grader_version"], 0)


class TestReliabilityContract(unittest.TestCase):
    """AGENTS.md #8 contract — engine ke apne stats par."""

    def test_agent_stats_still_works(self):
        m, s = stats.agent_stats({"t1": [1.0, 0.0], "t2": [1.0, 1.0]})
        self.assertEqual(m, 0.75)
        self.assertGreater(s, 0.0)

    def test_p_of_diff_untouched(self):
        p, d = stats.p_of_diff({"t1": [1, 1]}, {"t1": [0, 0]})
        self.assertLess(p, 0.06)
        self.assertEqual(d, 1.0)


if __name__ == "__main__":
    unittest.main()
