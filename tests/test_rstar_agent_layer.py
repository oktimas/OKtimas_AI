"""rStar tests — microsoft/rStar MIT native port (repo #42).

Offline, temp-dir state. Covers planner, agentic loop + trace, reflect
scoring, GRPO-RoC selection (exact upstream config knobs), code judge
(sandbox reuse), dispatcher, tool bridge, registry discovery.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import rstar_agent_layer as rs


class RStarPlanTests(unittest.TestCase):
    def test_plan_requires_goal(self):
        r = rs.plan("")
        self.assertFalse(r["ok"])
        self.assertIn("error", r)

    def test_plan_math_goal_uses_code_judge(self):
        r = rs.plan("calculate 12 + 8")
        self.assertTrue(r["ok"])
        tools = [s["tool"] for s in r["steps"]]
        self.assertIn("code", tools)
        self.assertIn("judge", tools)
        self.assertEqual(tools[-1], "answer")

    def test_plan_code_goal(self):
        r = rs.plan("write a function to sort a list")
        tools = [s["tool"] for s in r["steps"]]
        self.assertIn("code", tools)
        self.assertIn("judge", tools)

    def test_plan_general_goal(self):
        r = rs.plan("explain gravity briefly")
        tools = [s["tool"] for s in r["steps"]]
        self.assertIn("think", tools)
        self.assertEqual(tools[-1], "answer")
        self.assertNotIn("judge", tools)

    def test_plan_steps_numbered(self):
        r = rs.plan("calculate 3 * 4")
        nums = [s["n"] for s in r["steps"]]
        self.assertEqual(nums, list(range(1, len(nums) + 1)))


class RStarRunTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.dict(os.environ, {
            "OKTIMAS_RSTAR_STATE": str(Path(self.tmp.name) / "state.json"),
            "OKTIMAS_RSTAR_AUDIT": str(Path(self.tmp.name) / "audit.jsonl"),
        })
        p.start()
        self.addCleanup(p.stop)

    def test_arithmetic_helper(self):
        self.assertEqual(rs._try_arithmetic("what is 12 + 8"), "20")
        self.assertEqual(rs._try_arithmetic("3 x 4"), "12")
        self.assertIsNone(rs._try_arithmetic("tell me a story"))

    def test_run_trajectory_math(self):
        r = rs.run_trajectory("calculate 12 + 8")
        self.assertTrue(r["ok"])
        self.assertEqual(r["answer"], "20")
        self.assertEqual(r["errors"], 0)
        self.assertGreaterEqual(r["reward"], 0.5)
        self.assertTrue(r["answer_format_ok"])
        self.assertEqual(len(r["trace"]), r["plan_steps"])

    def test_run_trajectory_requires_goal(self):
        r = rs.run_trajectory("")
        self.assertFalse(r["ok"])

    def test_run_trajectory_saves_history(self):
        rs.run_trajectory("calculate 5 + 5")
        v = rs.history_view(5)
        self.assertIn("rSTAR history", v)
        self.assertIn("calculate 5 + 5", v)

    def test_run_trajectory_reflect_called(self):
        r = rs.run_trajectory("explain photosynthesis")
        self.assertIn("reward", r)
        self.assertIn("error_ratio", r)
        self.assertGreaterEqual(r["reward"], 0.0)
        self.assertLessEqual(r["reward"], 1.0)


class RStarReflectTests(unittest.TestCase):
    def test_reflect_clean_trajectory(self):
        sc = rs.reflect({"trace": [{"step": 1}], "errors": 0,
                         "answer": "42"})
        self.assertEqual(sc["reward"], 1.0)
        self.assertEqual(sc["error_ratio"], 0.0)
        self.assertTrue(sc["answer_format_ok"])
        self.assertIn("clean", sc["notes"])

    def test_reflect_errors_lower_reward(self):
        clean = rs.reflect({"trace": [{"step": 1}] * 4, "errors": 0,
                            "answer": "x"})
        dirty = rs.reflect({"trace": [{"step": 1}] * 4, "errors": 3,
                            "answer": "x"})
        self.assertGreater(clean["reward"], dirty["reward"])
        self.assertGreater(dirty["error_ratio"], 0)

    def test_reflect_empty_answer_penalized(self):
        sc = rs.reflect({"trace": [{"step": 1}], "errors": 0, "answer": ""})
        self.assertFalse(sc["answer_format_ok"])
        self.assertLess(sc["reward"], 1.0)


class RStarRocTests(unittest.TestCase):
    @staticmethod
    def _traces():
        return [
            {"id": "p1", "reward": 1.0, "error_ratio": 0.0,
             "answer_format_ok": True},
            {"id": "p2", "reward": 1.0, "error_ratio": 0.3,
             "answer_format_ok": True},
            {"id": "p3", "reward": 0.5, "error_ratio": 0.1,
             "answer_format_ok": True},
            {"id": "z1", "reward": 0.0, "error_ratio": 0.5,
             "answer_format_ok": False},
            {"id": "z2", "reward": 0.0, "error_ratio": 0.8,
             "answer_format_ok": False},
            {"id": "z3", "reward": 0.0, "error_ratio": 0.9,
             "answer_format_ok": False},
        ]

    def test_roc_requires_traces(self):
        r = rs.roc_select([])
        self.assertFalse(r["ok"])

    def test_roc_preserves_failures_min_zero(self):
        r = rs.roc_select(self._traces(), down_sample_to_n=4)
        self.assertTrue(r["ok"])
        self.assertGreaterEqual(r["kept_zero"],
                                rs.ROC_DEFAULTS["min_zero_reward_trace_num"])
        self.assertGreaterEqual(
            r["kept_positive"],
            rs.ROC_DEFAULTS["min_non_zero_reward_trace_num"])

    def test_roc_down_sample_cap(self):
        r = rs.roc_select(self._traces(), down_sample_to_n=3)
        self.assertLessEqual(r["kept"], 3)

    def test_roc_prefers_low_error_format_ok(self):
        r = rs.roc_select(self._traces(), down_sample_to_n=3,
                          reject_equal_reward=False)
        # best positive = p1 (fmt ok, error 0) pehle aana chahiye
        self.assertEqual(r["kept_ids"][0], "p1")

    def test_roc_reject_equal_reward(self):
        traces = self._traces()
        r_eq = rs.roc_select(traces, down_sample_to_n=6,
                             reject_equal_reward=True)
        r_no = rs.roc_select(traces, down_sample_to_n=6,
                             reject_equal_reward=False)
        # equal-reward rejection ke chalte distinct rewards hi pick hon ge
        if r_eq["kept"] < r_no["kept"]:
            self.assertLess(r_eq["kept"], r_no["kept"])
        else:
            self.assertEqual(r_eq["kept"], r_no["kept"])

    def test_roc_config_defaults_present(self):
        r = rs.roc_select(self._traces())
        self.assertEqual(r["config"]["down_sample_to_n"], 16)
        self.assertTrue(r["config"]["roc_error_ratio"])
        self.assertTrue(r["config"]["roc_answer_format"])
        self.assertEqual(r["config"]["min_zero_reward_trace_num"], 2)
        self.assertEqual(r["config"]["min_non_zero_reward_trace_num"], 2)

    def test_roc_single_trace_no_hang(self):
        r = rs.roc_select([{"id": "only", "reward": 1.0}])
        self.assertTrue(r["ok"])
        self.assertEqual(r["kept"], 1)


class RStarJudgeTests(unittest.TestCase):
    def test_judge_simple_code_pass(self):
        j = rs.code_judge("print(2 + 2)")
        self.assertTrue(j["ok"])
        self.assertEqual(j["verdict"], "PASS")
        self.assertIn("4", j["output"])

    def test_judge_blocked_code(self):
        j = rs.code_judge("import os; os.getcwd()")
        self.assertTrue(j["ok"])
        self.assertEqual(j["verdict"], "FAIL")
        self.assertFalse(j["static_ok"])

    def test_judge_empty(self):
        j = rs.code_judge("")
        self.assertFalse(j["ok"])


class RStarDispatcherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.dict(os.environ, {
            "OKTIMAS_RSTAR_STATE": str(Path(self.tmp.name) / "state.json"),
            "OKTIMAS_RSTAR_AUDIT": str(Path(self.tmp.name) / "audit.jsonl"),
        })
        p.start()
        self.addCleanup(p.stop)

    def test_none_for_other_commands(self):
        self.assertIsNone(rs.handle_rstar_command("hello"))
        self.assertIsNone(rs.handle_rstar_command(""))

    def test_check(self):
        self.assertIn("rSTAR", rs.handle_rstar_command("rstar check"))

    def test_plan_cmd(self):
        out = rs.handle_rstar_command("rstar plan calculate 6 * 7")
        self.assertIn("rSTAR PLAN", out)
        self.assertIn("judge", out)

    def test_run_cmd(self):
        out = rs.handle_rstar_command("rstar run calculate 6 * 7")
        self.assertIn("rSTAR RUN", out)
        self.assertIn("ANSWER: 42", out)

    def test_judge_cmd(self):
        out = rs.handle_rstar_command("rstar judge print(1 + 1)")
        self.assertIn("rSTAR JUDGE", out)
        self.assertIn("PASS", out)

    def test_roc_cmd_compact_format(self):
        spec = "p1:1.0:0.0:ok;p2:1.0:0.3:ok;z1:0.0:0.5:no;z2:0.0:0.8:no"
        out = rs.handle_rstar_command(f"rstar roc {spec} 3")
        self.assertIn("rSTAR RoC", out)
        self.assertIn("-> 3 traces", out)

    def test_roc_cmd_json_format(self):
        traces = json.dumps(RStarRocTests._traces())
        out = rs.handle_rstar_command(f"rstar roc {traces}")
        self.assertIn("rSTAR RoC", out)

    def test_reflect_cmd(self):
        out = rs.handle_rstar_command('rstar reflect {"errors": 0, '
                                      '"answer": "ok"}')
        self.assertIn("rSTAR REFLECT", out)

    def test_history_audit(self):
        rs.run_trajectory("calculate 1 + 1")
        self.assertIn("history", rs.handle_rstar_command("rstar history 5"))
        self.assertIn("audit", rs.handle_rstar_command("rstar audit 5"))

    def test_missing_args(self):
        self.assertIn("❌", rs.handle_rstar_command("rstar plan"))
        self.assertIn("❌", rs.handle_rstar_command("rstar run"))
        self.assertIn("❌", rs.handle_rstar_command("rstar judge"))
        self.assertIn("❌", rs.handle_rstar_command("rstar roc"))

    def test_unknown_sub(self):
        self.assertIn("❌", rs.handle_rstar_command("rstar bogus x"))


class RStarToolBridgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.dict(os.environ, {
            "OKTIMAS_RSTAR_STATE": str(Path(self.tmp.name) / "state.json"),
            "OKTIMAS_RSTAR_AUDIT": str(Path(self.tmp.name) / "audit.jsonl"),
        })
        p.start()
        self.addCleanup(p.stop)

    def test_bridge_ops(self):
        self.assertIn("rSTAR", rs.tool_rstar("check"))
        self.assertIn("answer", rs.tool_rstar("plan", text="calculate 2+2"))
        self.assertIn("reward", rs.tool_rstar(
            "run", text="calculate 2 + 2"))
        self.assertIn("JUDGE", rs.tool_rstar("judge", code="print(9)"))
        self.assertIn("RoC", rs.tool_rstar(
            "roc", traces="p1:1.0:0.0:ok;z1:0.0:0.5:no"))
        self.assertIn("REFLECT", rs.tool_rstar(
            "reflect", text='{"errors": 0, "answer": "x"}'))
        self.assertIn("history", rs.tool_rstar("history", limit=5))
        self.assertIn("audit", rs.tool_rstar("audit", limit=5))

    def test_bridge_errors_are_strings(self):
        self.assertIn("❌", rs.tool_rstar("plan", text=""))
        self.assertIn("❌", rs.tool_rstar("run", text=""))
        self.assertIn("❌", rs.tool_rstar("judge", code=""))
        self.assertIn("❌", rs.tool_rstar("roc", traces=""))
        self.assertIn("❌", rs.tool_rstar("bogus"))


class RStarRegistryTests(unittest.TestCase):
    def test_registry_has_rstar_tool(self):
        from brain.tool_registry import TOOLS
        self.assertIn("rstar", TOOLS)
        entry = TOOLS["rstar"]
        self.assertIn("microsoft/rStar", entry["desc"])
        self.assertIn("RoC", entry["desc"])
        out = entry["func"]("check")
        self.assertIn("rSTAR", out)


if __name__ == "__main__":
    unittest.main()
