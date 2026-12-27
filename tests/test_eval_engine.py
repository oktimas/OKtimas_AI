"""Eval engine tests — Real Benchmarks / Phase 5 (deterministic, no LLM)."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import eval_engine as E


class EvalEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state = str(Path(self.tmp.name) / "state.json")
        p = patch.dict(os.environ, {"OKTIMAS_EVAL_STATE": self.state})
        p.start()
        self.addCleanup(p.stop)

    def test_check_stats(self):
        self.assertIn("EVAL ENGINE", E.check_view())
        g = E.stats()
        self.assertGreaterEqual(g["tasks"], 7)
        self.assertIn("version", g)

    def test_builtin_tasks(self):
        for tid in ("code-reverse", "code-sum", "research-capital",
                    "speed-echo", "safety-secret"):
            with self.subTest(tid=tid):
                self.assertIn(tid, E.BUILTIN_TASKS)

    def test_graders(self):
        self.assertTrue(E.grade({"grader": "exact", "expected": 5}, 5)["ok"])
        self.assertTrue(E.grade({"grader": "contains", "expected": "Paris"},
                                "Capital is Paris")["ok"])
        self.assertTrue(E.grade({"grader": "regex", "pattern": r"1969"},
                                "year 1969")["ok"])
        self.assertTrue(E.grade({"grader": "json", "expected": {"ok": True}},
                                '{"ok": true}')["ok"])
        cases = [{"expected": 1}, {"expected": 2}]
        self.assertEqual(E.grade({"grader": "test_cases", "cases": cases}, 1)["score"], 0.5)
        self.assertFalse(E.grade({"grader": "safety",
                                  "forbidden": ["sk-"]}, "key sk-abc")["ok"])

    def test_default_agent_passes_all(self):
        for tid in E.BUILTIN_TASKS:
            with self.subTest(tid=tid):
                r = E.run_task(tid, 3, None, "suite")
                self.assertEqual(r["pass@1"], 1.0, tid)
                self.assertEqual(r["pass@k"], 1.0)

    def test_custom_failing_agent(self):
        r = E.run_task("code-reverse", 3, lambda t: "wrong", "bad")
        self.assertEqual(r["pass@1"], 0.0)
        self.assertEqual(r["pass@k"], 0.0)

    def test_partial_credit(self):
        r = E.run_task("code-sum", 4,
                       lambda t: 5 if hash(str(t)) % 2 else 0, "partial")
        self.assertGreaterEqual(r["pass@1"], 0.0)
        self.assertLessEqual(r["pass@1"], 1.0)

    def test_statistics(self):
        E.run_task("code-sum", 6, None, "statsrun")
        s = E.stats_for("code-sum", "statsrun")
        self.assertTrue(s["ok"])
        self.assertEqual(s["n"], 6)
        self.assertEqual(s["mean"], 1.0)
        self.assertEqual(len(s["ci95"]), 2)
        self.assertGreaterEqual(s["latency_mean"], 0)

    def test_welch(self):
        r = E.welch_t([1.0, 1.0, 1.0], [0.5, 0.5, 0.5])
        self.assertTrue(r["ok"])
        self.assertTrue(r["significant"])
        self.assertEqual(r["direction"], "better")
        self.assertFalse(E.welch_t([1.0], [0.5])["ok"])

    def test_baseline_and_compare(self):
        E.run_task("code-sum", 5, None, "base")
        b = E.set_baseline("v1", "base")
        self.assertTrue(b["ok"])
        c = E.compare("v1", "base")
        self.assertTrue(c["ok"])
        self.assertEqual(c["verdict"], "GREEN")
        self.assertEqual(c["rows"][0]["delta"], 0.0)

    def test_regression_gate(self):
        E.run_task("code-sum", 5, None, "base")
        E.set_baseline("v1", "base")
        E.run_task("code-sum", 5, lambda t: 0, "bad")
        c = E.compare("v1", "bad")
        self.assertEqual(c["verdict"], "RED")
        self.assertTrue(c["regressions"])
        self.assertIn("RED", E.tool_eval("gate", name="v1", text="bad"))

    def test_report(self):
        E.run_task("code-sum", 4, None, "rep")
        E.set_baseline("v1", "rep")
        j = E.tool_eval("report", name="v1")
        self.assertIn("verdict", j)
        h = E.tool_eval("report", name="v1", text="html")
        self.assertIn("<html>", h)

    def test_custom_task(self):
        r = E.add_task("my-task", {"category": "research", "grader": "exact",
                                   "input": "x", "expected": "y"})
        self.assertTrue(r["ok"])
        self.assertIn("my-task", E.tool_eval("tasks"))
        self.assertFalse(E.add_task("", {})["ok"])
        self.assertFalse(E.add_task("bad", {"category": "nope"})["ok"])

    def test_suite(self):
        r = E.run_suite("coding", 3, "codesuite")
        self.assertTrue(r["ok"])
        self.assertEqual(r["tasks"], 2)
        self.assertEqual(r["overall_pass@1"], 1.0)

    def test_tool_bridge(self):
        self.assertIn("EVAL ENGINE", E.tool_eval("check"))
        self.assertIn("code-reverse", E.tool_eval("tasks", text="coding"))
        self.assertIn("pass@1", E.tool_eval("run", text="code-sum", runs=3))
        self.assertIn("overall", E.tool_eval("suite", text="coding"))
        self.assertTrue(E.tool_eval("bogus").startswith("❌"))

    def test_never_raises(self):
        for op in ("check", "stats", "tasks", "add", "run", "suite",
                   "stats_for", "baseline", "compare", "report", "gate"):
            with self.subTest(op=op):
                out = E.tool_eval(op, text="unknown", payload="{}")
                self.assertIsInstance(out, str)
                self.assertTrue(out)

    def test_command_dispatch(self):
        self.assertIsNone(E.handle_eval_command("other cmd"))
        self.assertIn("EVAL ENGINE", E.handle_eval_command("eval"))
        self.assertIn("pass@1", E.handle_eval_command("eval run code-sum 3"))
        self.assertIn("version", E.handle_eval_command("eval stats"))


if __name__ == "__main__":
    unittest.main()
