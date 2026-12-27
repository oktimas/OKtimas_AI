"""Lumos tests — allenai/lumos MIT native port (repo #44).

Offline, temp-dir state. Covers planning module, grounding module
(intent -> tool), execution module (local safe tools), iterative vs
onetime formulations, unified data format, dispatcher, tool bridge,
registry discovery.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import lumos_layer as lm


class LumosPlanningTests(unittest.TestCase):
    def test_plan_requires_task(self):
        r = lm.plan("")
        self.assertFalse(r["ok"])
        self.assertIn("error", r)

    def test_plan_offline_shape(self):
        r = lm.plan("research the best SQL databases")
        self.assertTrue(r["ok"])
        self.assertEqual(r["source"], "offline")
        self.assertGreaterEqual(len(r["subgoals"]), 3)
        self.assertLessEqual(len(r["subgoals"]), lm.MAX_SUBGOALS)
        nums = [s["n"] for s in r["subgoals"]]
        self.assertEqual(nums, list(range(1, len(nums) + 1)))

    def test_plan_kind_detection(self):
        self.assertEqual(lm.plan("research X")["kind"], "research")
        self.assertEqual(lm.plan("build a website")["kind"], "build")
        self.assertEqual(lm.plan("fix the login bug")["kind"], "fix")
        self.assertEqual(lm.plan("analyze sales data")["kind"], "analyze")
        self.assertEqual(lm.plan("plan a campaign")["kind"], "plan")
        self.assertEqual(lm.plan("buy milk")["kind"], "act")
        self.assertEqual(lm.plan("do something odd")["kind"], "general")

    def test_plan_research_has_synthesize(self):
        r = lm.plan("research quantum computing")
        intents = [s["intent"] for s in r["subgoals"]]
        self.assertIn("synthesize", intents)

    def test_plan_build_has_verify(self):
        r = lm.plan("build a parser")
        intents = [s["intent"] for s in r["subgoals"]]
        self.assertIn("verify", intents)

    def test_plan_llm_hook(self):
        def fake(mod, prompt):
            return "step one\nstep two\nstep three"
        lm.set_llm(fake)
        self.addCleanup(lm.set_llm, None)
        r = lm.plan("anything at all")
        self.assertEqual(r["source"], "llm")
        self.assertEqual(len(r["subgoals"]), 3)

    def test_plan_llm_failure_falls_back_offline(self):
        def boom(mod, prompt):
            raise RuntimeError("no llm")
        lm.set_llm(boom)
        self.addCleanup(lm.set_llm, None)
        r = lm.plan("research X")
        self.assertEqual(r["source"], "offline")


class LumosGroundingTests(unittest.TestCase):
    def test_ground_requires_subgoal(self):
        r = lm.ground("")
        self.assertFalse(r["ok"])

    def test_ground_calc(self):
        r = lm.ground("calculate 12 + 8")
        self.assertTrue(r["ok"])
        self.assertEqual(r["tool"], "calc")
        self.assertIn("12", r["args"]["expr"])

    def test_ground_search(self):
        r = lm.ground("search for recent papers on transformers")
        self.assertEqual(r["tool"], "search")
        self.assertIn("text", r["args"])

    def test_ground_time(self):
        r = lm.ground("what is today's date and time")
        self.assertEqual(r["tool"], "time")

    def test_ground_summarize(self):
        r = lm.ground("summarize the findings")
        self.assertEqual(r["tool"], "summarize")

    def test_ground_verify(self):
        r = lm.ground("verify the output format")
        self.assertEqual(r["tool"], "verify")

    def test_ground_deliver(self):
        r = lm.ground("deliver the final report")
        self.assertEqual(r["tool"], "report")

    def test_ground_default_fallback(self):
        r = lm.ground("zzz unknown intent wording")
        self.assertTrue(r["ok"])
        self.assertEqual(r["tool"], "think")

    def test_ground_llm_hook(self):
        def fake(mod, prompt):
            return json.dumps({"tool": "calc", "args": {"expr": "2 + 2"}})
        lm.set_llm(fake)
        self.addCleanup(lm.set_llm, None)
        r = lm.ground("anything")
        self.assertEqual(r["source"], "llm")
        self.assertEqual(r["tool"], "calc")

    def test_ground_llm_bad_json_falls_back(self):
        def fake(mod, prompt):
            return "not json at all"
        lm.set_llm(fake)
        self.addCleanup(lm.set_llm, None)
        r = lm.ground("search for x")
        self.assertEqual(r["source"], "offline")
        self.assertEqual(r["tool"], "search")


class LumosExecutionTests(unittest.TestCase):
    def test_exec_calc(self):
        self.assertEqual(lm.execute("calc", {"expr": "12 + 8"}), "20")
        self.assertEqual(lm.execute("calc", {"expr": "3 x 4"}), "12")
        self.assertIn("bad expression", lm.execute("calc", {"expr": "abc"}))
        self.assertIn("zero", lm.execute("calc", {"expr": "5 / 0"}))

    def test_exec_time(self):
        out = lm.execute("time", {})
        self.assertRegex(out, r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}")

    def test_exec_summarize(self):
        out = lm.execute("summarize",
                         {"text": "One. Two. Three. Four."})
        self.assertIn("One.", out)
        self.assertNotIn("Four.", out)

    def test_exec_verify(self):
        self.assertIn("PASS", lm.execute("verify", {"text": "ok"}))
        self.assertIn("EMPTY", lm.execute("verify", {"text": ""}))

    def test_exec_search_offline_no_network(self):
        out = lm.execute("search", {"text": "anything"})
        self.assertIn("offline", out)

    def test_exec_think_default(self):
        self.assertEqual(lm.execute("think", {"text": "hello"}), "hello")

    def test_exec_hook_overrides_local(self):
        lm.set_executor(lambda tool, args: f"HOOK:{tool}")
        self.addCleanup(lm.set_executor, None)
        self.assertEqual(lm.execute("calc", {"expr": "1+1"}), "HOOK:calc")

    def test_exec_hook_error_is_string(self):
        def boom(tool, args):
            raise RuntimeError("bad")
        lm.set_executor(boom)
        self.addCleanup(lm.set_executor, None)
        out = lm.execute("calc", {"expr": "1+1"})
        self.assertIn("executor error", out)


class LumosRunTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.dict(os.environ, {
            "OKTIMAS_LUMOS_STATE": str(Path(self.tmp.name) / "state.json"),
            "OKTIMAS_LUMOS_AUDIT": str(Path(self.tmp.name) / "audit.jsonl"),
        })
        p.start()
        self.addCleanup(p.stop)
        lm.set_llm(None)
        self.addCleanup(lm.set_llm, None)
        lm.set_executor(None)
        self.addCleanup(lm.set_executor, None)

    def test_run_iterative(self):
        r = lm.run_lumos("research AI safety news")
        self.assertTrue(r["ok"])
        self.assertEqual(r["formulation"], "iterative")
        self.assertEqual(len(r["steps"]), r["subgoals"])
        for st in r["steps"]:
            self.assertIn("subgoal", st)
            self.assertIn("action", st)
            self.assertIn("tool", st["action"])
            self.assertIn("observation", st)
        self.assertTrue(r["answer"])

    def test_run_onetime(self):
        r = lm.run_lumos("build a CLI tool", formulation="onetime")
        self.assertTrue(r["ok"])
        self.assertEqual(r["formulation"], "onetime")
        self.assertEqual(len(r["steps"]), r["subgoals"])

    def test_run_unknown_formulation_defaults_iterative(self):
        r = lm.run_lumos("analyze logs", formulation="bogus")
        self.assertEqual(r["formulation"], "iterative")

    def test_run_requires_task(self):
        r = lm.run_lumos("")
        self.assertFalse(r["ok"])

    def test_run_saves_history_and_audit(self):
        lm.run_lumos("plan a trip")
        v = lm.history_view(5)
        self.assertIn("LUMOS history", v)
        self.assertIn("plan a trip", v)
        a = lm.audit_view(5)
        self.assertIn("LUMOS audit", a)
        self.assertIn("run", a)

    def test_iterative_feedback_injects_prior_obs(self):
        # verify/deliver steps prior observation receive karte hain
        r = lm.run_lumos("verify and deliver the audit report")
        texts = [st["subgoal"] for st in r["steps"]]
        self.assertTrue(any("(after:" in t for t in texts))

    def test_unified_format(self):
        f = lm.unified_format("research black holes")
        self.assertTrue(f["ok"])
        self.assertTrue(f["unified"])
        inst = f["instances"][0]
        self.assertEqual(len(inst["plan"]), len(inst["actions"]))
        self.assertEqual(len(inst["plan"]), len(inst["observations"]))
        self.assertTrue(inst["output"])
        # JSON-serializable
        json.dumps(f)


class LumosDispatcherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.dict(os.environ, {
            "OKTIMAS_LUMOS_STATE": str(Path(self.tmp.name) / "state.json"),
            "OKTIMAS_LUMOS_AUDIT": str(Path(self.tmp.name) / "audit.jsonl"),
        })
        p.start()
        self.addCleanup(p.stop)
        lm.set_llm(None)
        self.addCleanup(lm.set_llm, None)

    def test_none_for_other_commands(self):
        self.assertIsNone(lm.handle_lumos_command("hello world"))
        self.assertIsNone(lm.handle_lumos_command(""))

    def test_check(self):
        out = lm.handle_lumos_command("lumos check")
        self.assertIn("LUMOS", out)
        self.assertIn(lm.SOURCE, out)
        self.assertIn("MIT", out)

    def test_tools_cmd(self):
        out = lm.handle_lumos_command("lumos tools")
        self.assertIn("grounding registry", out)
        self.assertIn("calc", out)

    def test_plan_cmd(self):
        out = lm.handle_lumos_command("lumos plan research AI history")
        self.assertIn("LUMOS PLAN", out)
        self.assertIn("subgoals", out)

    def test_ground_cmd(self):
        out = lm.handle_lumos_command("lumos ground calculate 5 + 5")
        self.assertIn("LUMOS GROUND", out)
        self.assertIn("calc", out)

    def test_run_cmd_iterative(self):
        out = lm.handle_lumos_command("lumos run research transformers")
        self.assertIn("LUMOS RUN", out)
        self.assertIn("[iterative]", out)

    def test_run_cmd_onetime_trailing(self):
        out = lm.handle_lumos_command("lumos run build a parser onetime")
        self.assertIn("[onetime]", out)

    def test_format_cmd(self):
        out = lm.handle_lumos_command("lumos format research X")
        obj = json.loads(out)
        self.assertTrue(obj["unified"])

    def test_history_audit(self):
        self.assertIn("history",
                      lm.handle_lumos_command("lumos history 5"))
        self.assertIn("audit",
                      lm.handle_lumos_command("lumos audit 5"))

    def test_missing_args(self):
        self.assertIn("❌", lm.handle_lumos_command("lumos plan"))
        self.assertIn("❌", lm.handle_lumos_command("lumos ground"))
        self.assertIn("❌", lm.handle_lumos_command("lumos run"))
        self.assertIn("❌", lm.handle_lumos_command("lumos format"))

    def test_unknown_sub(self):
        self.assertIn("❌", lm.handle_lumos_command("lumos bogus x"))

    def test_agentlumos_alias(self):
        out = lm.handle_lumos_command("agentlumos check")
        self.assertIn("LUMOS", out)


class LumosToolBridgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.dict(os.environ, {
            "OKTIMAS_LUMOS_STATE": str(Path(self.tmp.name) / "state.json"),
            "OKTIMAS_LUMOS_AUDIT": str(Path(self.tmp.name) / "audit.jsonl"),
        })
        p.start()
        self.addCleanup(p.stop)
        lm.set_llm(None)
        self.addCleanup(lm.set_llm, None)

    def test_bridge_ops(self):
        self.assertIn("LUMOS", lm.tool_lumos("check"))
        self.assertIn("registry", lm.tool_lumos("tools"))
        self.assertIn("1.", lm.tool_lumos("plan", text="research X"))
        self.assertIn("GROUND", lm.tool_lumos(
            "ground", text="calculate 1 + 1"))
        self.assertIn("RUN", lm.tool_lumos(
            "run", text="research Y"))
        self.assertIn("unified", lm.tool_lumos(
            "format", text="research Z").lower())
        self.assertIn("history", lm.tool_lumos("history", limit=5))
        self.assertIn("audit", lm.tool_lumos("audit", limit=5))

    def test_bridge_errors_are_strings(self):
        self.assertIn("❌", lm.tool_lumos("plan", text=""))
        self.assertIn("❌", lm.tool_lumos("ground", text=""))
        self.assertIn("❌", lm.tool_lumos("run", text=""))
        self.assertIn("❌", lm.tool_lumos("bogus"))


class LumosRegistryTests(unittest.TestCase):
    def test_registry_has_lumos_tool(self):
        from brain.tool_registry import TOOLS
        self.assertIn("lumos", TOOLS)
        entry = TOOLS["lumos"]
        self.assertIn("allenai/lumos", entry["desc"])
        self.assertIn("Grounding", entry["desc"])
        out = entry["func"]("check")
        self.assertIn("LUMOS", out)


if __name__ == "__main__":
    unittest.main()
