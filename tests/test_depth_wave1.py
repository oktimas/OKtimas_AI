"""Depth wave 1 — real engine tier tests (deterministic, offline).

Covers 10 agent-framework rows:
  installed real libs: langchain, langgraph, autogen, openai-agents, smolagents,
                       pydantic-ai, haystack
  native engines:       crewai, google-adk, dspy

Run: python -m unittest tests.test_depth_wave1 -v
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import depth_wave1_engines as eng  # noqa: E402


class InfoTests(unittest.TestCase):
    def test_info_lists_ten_engines(self):
        info = eng.depth_wave1_get_info()
        self.assertTrue(info["ok"])
        self.assertEqual(len(info["engines"]), 10)
        self.assertEqual(info["real_count"] + info["native_count"], 10)
        self.assertGreaterEqual(info["real_count"], 7)


class LangChainTests(unittest.TestCase):
    def test_format_prompt(self):
        out = eng.langchain_format_prompt("Hi {name}, {n} times", {"name": "Hassan", "n": 3})
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["text"], "Hi Hassan, 3 times")

    def test_missing_variable_reported(self):
        out = eng.langchain_format_prompt("Hi {name}", {})
        self.assertFalse(out["ok"])

    def test_chain(self):
        out = eng.langchain_run_chain("double,inc", 5)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["result"], 11)

    def test_parallel(self):
        out = eng.langchain_run_parallel("a=double,b=square", 3)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["result"], {"a": 6, "b": 9})

    def test_fallbacks(self):
        out = eng.langchain_run_fallbacks("fail,double", "inc,inc", 5)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["result"], 7)


class LangGraphTests(unittest.TestCase):
    def test_linear_graph(self):
        out = eng.langgraph_run_graph("inc,double", 1)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["x"], 4)
        self.assertEqual(out["trace"], ["inc", "double"])

    def test_conditional_branch(self):
        big = eng.langgraph_run_branch(7, 5)
        small = eng.langgraph_run_branch(2, 5)
        self.assertEqual(big["branch"], "big")
        self.assertEqual(big["x"], 107)
        self.assertEqual(small["branch"], "small")
        self.assertEqual(small["x"], 2)

    def test_checkpointer(self):
        out = eng.langgraph_run_checkpoint("inc", 1, "t-depth")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["runs"], [2, 3])
        self.assertEqual(out["trace"], ["inc", "inc"])


class AutoGenTests(unittest.TestCase):
    def test_no_termination(self):
        out = eng.autogen_check_termination("hello\nworld", max_messages=3)
        self.assertTrue(out["ok"], out)
        self.assertFalse(out["terminated"])

    def test_text_termination(self):
        out = eng.autogen_check_termination("hello\nTERMINATE", max_messages=5)
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["terminated"])

    def test_max_messages_termination(self):
        out = eng.autogen_check_termination("a\nb\nc", max_messages=3)
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["terminated"])


class OpenAIAgentsTests(unittest.TestCase):
    def test_tool_schema(self):
        out = eng.openai_agents_tool_schema()
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["name"], "add")
        self.assertEqual(out["params"], ["a", "b"])

    def test_build_agent(self):
        out = eng.openai_agents_build_agent("oktimas", "Be honest.", True)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["name"], "oktimas")
        self.assertEqual(out["tools"], ["add"])


class SmolagentsTests(unittest.TestCase):
    def test_python_executor(self):
        out = eng.smolagents_run_python("x = 2 + 3\nx * 2")
        self.assertTrue(out["ok"], out)
        self.assertEqual(float(out["output"]), 10.0)

    def test_blocked_import(self):
        out = eng.smolagents_run_python("import os\nos.getcwd()")
        self.assertFalse(out["ok"])

    def test_tool_call(self):
        out = eng.smolagents_tool_call(2, 3)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["result"], 5)


class PydanticAiTests(unittest.TestCase):
    def test_offline_run(self):
        out = eng.pydantic_ai_run("Say hello", "Be brief.")
        self.assertTrue(out["ok"], out)
        self.assertTrue(out["output"])
        self.assertGreaterEqual(out["requests"], 1)


class HaystackTests(unittest.TestCase):
    def test_split(self):
        out = eng.haystack_split_text("one two three four five", 2)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 3)
        self.assertEqual(out["chunks"][0].strip(), "one two")


class CrewAiNativeTests(unittest.TestCase):
    def test_plan_with_context_order(self):
        agents = [{"role": "researcher", "goal": "find"}, {"role": "writer", "goal": "write"}]
        tasks = [{"description": "find facts", "expected_output": "facts"},
                 {"description": "write report", "context": [0], "agent": "writer"}]
        out = eng.crewai_plan_crew(agents, tasks)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["order"], [0, 1])
        self.assertEqual(out["steps"][1]["agent"], "writer")

    def test_cycle_reported(self):
        agents = [{"role": "a"}]
        tasks = [{"description": "x", "context": [1]}, {"description": "y", "context": [0]}]
        out = eng.crewai_plan_crew(agents, tasks)
        self.assertFalse(out["ok"])
        self.assertIn("cycle", out["error"])

    def test_deliverable_check(self):
        out = eng.crewai_check_deliverable("The report covers revenue and costs", "revenue costs summary")
        self.assertTrue(out["ok"], out)
        self.assertIn("score", out)
        self.assertTrue(out["passed"])


class AdkNativeTests(unittest.TestCase):
    def test_sequential(self):
        out = eng.adk_run_workflow("sequential", ["s1:inc:count", "s2:append:trace"], {"count": 0})
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["state"]["count"], 1)
        self.assertEqual(out["state"]["trace"], ["s2"])

    def test_loop(self):
        out = eng.adk_run_workflow("loop", ["a:inc:count"], {}, max_iterations=3)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["state"]["count"], 3)

    def test_parallel(self):
        out = eng.adk_run_workflow("parallel", ["a:inc:x", "b:inc:y"], {"x": 0, "y": 0})
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["state"], {"x": 1, "y": 1})

    def test_bad_step(self):
        out = eng.adk_run_workflow("sequential", ["s1:explode:x"], {})
        self.assertFalse(out["ok"])


class DspyNativeTests(unittest.TestCase):
    def test_parse_signature(self):
        out = eng.dspy_parse_signature("context, question -> answer")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["inputs"], ["context", "question"])
        self.assertEqual(out["outputs"], ["answer"])

    def test_bad_signature(self):
        self.assertFalse(eng.dspy_parse_signature("no arrow here")["ok"])

    def test_metric_token_f1(self):
        out = eng.dspy_metric_score("the quick brown fox", "the quick fox", "token_f1")
        self.assertTrue(out["ok"], out)
        self.assertAlmostEqual(out["score"], 0.8571, places=3)

    def test_metric_exact(self):
        self.assertEqual(eng.dspy_metric_score("Yes", "yes", "exact")["score"], 1.0)

    def test_select_demos(self):
        out = eng.dspy_select_demos(
            [{"input": "a", "output": "x", "score": 0.2},
             {"input": "b", "output": "y", "score": 0.9}], k=1)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["count"], 1)
        self.assertEqual(out["demos"][0]["index"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
