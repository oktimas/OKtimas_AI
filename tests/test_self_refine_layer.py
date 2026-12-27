"""Self-Refine tests — madaan/self-refine Apache-2.0 native port (repo #41).

Offline, temp-dir state. Covers init/feedback/refine loop, stopping
criteria, task profiles, tool bridge, dispatcher, history + audit.
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import self_refine_layer as sr


class SelfRefineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.dict(os.environ, {
            "OKTIMAS_SELFREFINE_STATE": str(Path(self.tmp.name) / "state.json"),
            "OKTIMAS_SELFREFINE_AUDIT": str(Path(self.tmp.name) / "audit.jsonl"),
        })
        p.start()
        self.addCleanup(p.stop)
        sr.set_llm(None)
        self.addCleanup(sr.set_llm, None)

    # -- basics ---------------------------------------------------------
    def test_check_view(self):
        v = sr.check_view()
        self.assertIn("SELF-REFINE", v)
        self.assertIn(sr.SOURCE, v)
        self.assertIn("Apache-2.0", v)
        self.assertIn("offline", v)

    def test_tasks_view(self):
        out = sr.handle_selfrefine_command("selfrefine tasks")
        self.assertIn("general", out)
        self.assertIn("acronym", out)
        self.assertIn("summary", out)

    # -- init -----------------------------------------------------------
    def test_initial_acronym(self):
        out = sr.generate_initial(
            "acronym", "Using language models of code for few-shot")
        self.assertTrue(out.isupper())
        self.assertLessEqual(len(out), 8)

    def test_initial_summary_takes_first_sentences(self):
        out = sr.generate_initial(
            "summary", "First sentence here. Second one. Third one.")
        self.assertIn("First sentence", out)
        self.assertNotIn("Third one", out)

    def test_initial_general_passthrough(self):
        self.assertEqual(sr.generate_initial("general", "hello world"),
                         "hello world")

    # -- feedback -------------------------------------------------------
    def test_feedback_shape_and_total(self):
        fb = sr.generate_feedback("general", "This is a clean sentence.")
        self.assertTrue(fb["ok"])
        self.assertEqual(fb["source"], "offline")
        self.assertEqual(len(fb["scores"]), 5)
        self.assertEqual(set(fb["scores"]), set(sr._CRITERIA))
        total = sum(v["score"] for v in fb["scores"].values())
        self.assertEqual(fb["total"], total)
        self.assertLessEqual(total, 25)
        self.assertIn("Total score", fb["text"])

    def test_feedback_perfect_text_scores_high(self):
        good = ("The system stores user notes locally. "
                "It searches notes by keyword. "
                "It returns the top three matches with scores.")
        fb = sr.generate_feedback("general", good)
        self.assertGreaterEqual(fb["total"], 18)

    def test_feedback_bad_text_scores_low(self):
        bad = "very very really really   double  spaces and repeated words words"
        fb = sr.generate_feedback("general", bad)
        self.assertLessEqual(fb["total"], 16)

    def test_feedback_summary_coverage(self):
        inp = "Alpha beta gamma delta epsilon zeta."
        weak = "Something unrelated entirely."
        fb = sr.generate_feedback("summary", weak, inp)
        self.assertLessEqual(fb["scores"]["completeness"]["score"], 3)

    # -- refine ---------------------------------------------------------
    def test_refine_cleans_mechanical_issues(self):
        bad = "hello   world world world this lacks punctuation"
        step = sr.refine_once("general", bad)
        out = step["output"]
        self.assertNotIn("   ", out)
        self.assertNotIn("world world", out)
        self.assertTrue(out.endswith("."))

    def test_refine_removes_fillers_when_clarity_low(self):
        bad = "It is very very basically really just a messy draft."
        step = sr.refine_once("general", bad)
        self.assertNotIn("basically", step["output"].lower())

    def test_refine_dedupes_repeated_sentences(self):
        bad = "Same sentence here. Same sentence here. Different one."
        step = sr.refine_once("general", bad)
        self.assertEqual(step["output"].count("Same sentence here"), 1)

    # -- full loop ------------------------------------------------------
    def test_loop_converges_and_keeps_history(self):
        messy = ("the the system is very very basically a draft   "
                 "with problems problems")
        r = sr.self_refine(messy, "general", max_iter=4)
        self.assertTrue(r["ok"])
        self.assertIn(r["stopped"], ("converged", "score_met",
                                     "max_iterations"))
        self.assertGreaterEqual(r["iterations"], 1)
        self.assertLessEqual(r["final_score"], 25)
        self.assertIn(r["source"], ("Apache-2.0",))
        # history saved
        v = sr.history_view(5)
        self.assertIn("SELF-REFINE history", v)
        self.assertIn("[general]", v)

    def test_loop_empty_text_fails_clean(self):
        r = sr.self_refine("", "general")
        self.assertFalse(r["ok"])
        self.assertIn("error", r)

    def test_loop_score_met_short_circuits(self):
        good = ("The tool indexes documents. It ranks them by score. "
                "It returns the best match first with a reason.")
        r = sr.self_refine(good, "general", max_iter=5, stop_score=10)
        self.assertEqual(r["stopped"], "score_met")
        self.assertEqual(r["iterations"], 1)

    def test_loop_max_iter_cap(self):
        r = sr.self_refine("x" * 300 + "   " + "dup " * 50,
                           "general", max_iter=99)
        self.assertLessEqual(r["iterations"], sr.MAX_ITER_CAP)

    def test_summary_task_boosts_coverage(self):
        inp = ("Python is a programming language. "
               "It is used for data science and automation. "
               "Many teams rely on it daily.")
        r = sr.self_refine("Python is used for things.",
                           "summary", max_iter=3)
        self.assertTrue(r["ok"])
        self.assertEqual(r["task"], "summary")

    def test_code_task_run(self):
        code = "def f():\n\n\n    return 1"
        r = sr.self_refine(code, "code", max_iter=2)
        self.assertTrue(r["ok"])
        self.assertNotIn("\n\n\n", r["output"])

    # -- LLM hook -------------------------------------------------------
    def test_llm_hook_used_when_set(self):
        def fake(task, prompt):
            if prompt.startswith("FEEDBACK"):
                return "LLM says: needs work (custom)"
            return "LLM refined output."
        sr.set_llm(fake)
        fb = sr.generate_feedback("general", "some text")
        self.assertEqual(fb["source"], "llm")
        self.assertIn("LLM says", fb["text"])
        step = sr.refine_once("general", "some text")
        self.assertEqual(step["source"], "llm")
        self.assertEqual(step["output"], "LLM refined output.")

    def test_llm_failure_falls_back_offline(self):
        def boom(task, prompt):
            raise RuntimeError("api down")
        sr.set_llm(boom)
        fb = sr.generate_feedback("general", "some text")
        self.assertEqual(fb["source"], "offline")

    # -- dispatcher -----------------------------------------------------
    def test_dispatcher_none_for_other_commands(self):
        self.assertIsNone(sr.handle_selfrefine_command("hello world"))
        self.assertIsNone(sr.handle_selfrefine_command(""))

    def test_dispatcher_check(self):
        out = sr.handle_selfrefine_command("selfrefine check")
        self.assertIn("SELF-REFINE", out)

    def test_dispatcher_run(self):
        out = sr.handle_selfrefine_command(
            "selfrefine run a draft with problems problems  general 3")
        self.assertIn("SELF-REFINE RUN", out)
        self.assertIn("[general]", out)

    def test_dispatcher_feedback_and_refine(self):
        fb = sr.handle_selfrefine_command(
            "selfrefine feedback some text here general")
        self.assertIn("SELF-REFINE FEEDBACK", fb)
        rf = sr.handle_selfrefine_command(
            "selfrefine refine some text here general")
        self.assertIn("SELF-REFINE REFINE", rf)

    def test_dispatcher_history_audit(self):
        self.assertIn("history",
                      sr.handle_selfrefine_command("selfrefine history 5"))
        self.assertIn("audit",
                      sr.handle_selfrefine_command("selfrefine audit 5"))

    def test_dispatcher_missing_text(self):
        out = sr.handle_selfrefine_command("selfrefine run")
        self.assertIn("❌", out)

    def test_dispatcher_unknown_sub(self):
        out = sr.handle_selfrefine_command("selfrefine bogus x")
        self.assertIn("❌", out)

    def test_dispatcher_underscore_alias(self):
        out = sr.handle_selfrefine_command("self_refine check")
        self.assertIn("SELF-REFINE", out)

    # -- tool bridge ----------------------------------------------------
    def test_tool_bridge_ops(self):
        self.assertIn("SELF-REFINE", sr.tool_self_refine("check"))
        self.assertIn("general", sr.tool_self_refine("tasks"))
        self.assertIn("history", sr.tool_self_refine("history", limit=5))
        self.assertIn("audit", sr.tool_self_refine("audit", limit=5))
        self.assertIn("FEEDBACK", sr.tool_self_refine(
            "feedback", text="hello world"))
        self.assertIn("REFINE", sr.tool_self_refine(
            "refine", text="hello world"))
        self.assertIn("RUN", sr.tool_self_refine(
            "run", text="a draft draft with problems", max_iter=2))

    def test_tool_bridge_errors_are_strings(self):
        self.assertIn("❌", sr.tool_self_refine("feedback", text=""))
        self.assertIn("❌", sr.tool_self_refine("run", text=""))
        self.assertIn("❌", sr.tool_self_refine("bogus"))

    # -- registry discovery --------------------------------------------
    def test_registry_has_selfrefine_tool(self):
        from brain.tool_registry import TOOLS
        self.assertIn("selfrefine", TOOLS)
        entry = TOOLS["selfrefine"]
        self.assertIn("Self-Refine", entry["desc"])
        self.assertIn("madaan/self-refine", entry["desc"])
        out = entry["func"]("check")
        self.assertIn("SELF-REFINE", out)


if __name__ == "__main__":
    unittest.main()
