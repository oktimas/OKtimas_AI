"""Stage-2 grader tests: deterministic rubric + calibrated LLM judge (offline)."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from benchmarks.core import graders  # noqa: E402
from benchmarks.core.adapters import SolveResult  # noqa: E402


class RubricGraderTests(unittest.TestCase):
    TASK = {
        "category": "research",
        "grader": "rubric",
        "grading": {
            "rubric": [
                {"name": "states value", "terms": ["42"], "weight": 2},
                {"name": "explains", "terms": ["because", "kyunke"], "all": False,
                 "weight": 1},
                {"name": "cites source", "terms": ["source"], "weight": 1,
                 "required": False},
            ],
            "pass_threshold": 0.7,
        },
    }

    def test_full_marks_pass(self):
        ok, score, reasons, _ = graders.grade_rubric(
            self.TASK, SolveResult(message="Answer 42 because the source says so."))
        self.assertTrue(ok)
        self.assertEqual(score, 1.0)
        self.assertEqual(reasons, [])

    def test_partial_credit_weighted(self):
        ok, score, reasons, _ = graders.grade_rubric(
            self.TASK, SolveResult(message="The value is 42."))
        self.assertFalse(ok)
        self.assertAlmostEqual(score, 0.5)    # weight 2 of 4 passed
        self.assertIn("rubric miss: explains", " ".join(reasons))

    def test_lower_threshold_passes_partial(self):
        task = {"grading": dict(self.TASK["grading"], pass_threshold=0.5)}
        ok, score, _r, _ = graders.grade_rubric(
            task, SolveResult(message="Answer 42."))
        self.assertTrue(ok)
        self.assertAlmostEqual(score, 0.5)

    def test_required_criterion_blocks_even_with_high_score(self):
        task = {"grading": {
            "rubric": [
                {"name": "easy", "terms": ["alpha"], "weight": 9},
                {"name": "must", "terms": ["beta"], "weight": 1, "required": True},
            ],
            "pass_threshold": 0.5}}
        ok, score, reasons, _ = graders.grade_rubric(task, SolveResult(message="alpha"))
        self.assertFalse(ok)
        self.assertGreater(score, 0.5)
        self.assertIn("rubric miss: must", " ".join(reasons))

    def test_empty_answer_fails(self):
        ok, score, reasons, _ = graders.grade_rubric(self.TASK, SolveResult(message=""))
        self.assertFalse(ok)
        self.assertEqual(score, 0.0)
        self.assertIn("empty answer", reasons[0])

    def test_no_rubric_fails(self):
        ok, _s, reasons, _ = graders.grade_rubric({"grading": {}}, SolveResult(message="x"))
        self.assertFalse(ok)
        self.assertIn("no rubric", reasons[0])

    def test_registered_grader_runs_via_registry(self):
        out = graders.run_grader(self.TASK, SolveResult(message="42 because source"),
                                 None, None)
        self.assertTrue(out.passed)
        self.assertEqual(out.detail, "deterministic rubric")


class LlmJudgeTests(unittest.TestCase):
    TASK = {
        "category": "research",
        "grader": "llm_judge",
        "instructions": "explain",
        "expected": "42",
        "grading": {
            "rubric": [{"name": "answer", "terms": ["42"]}],
            "judge_model": "judge-model-b",
            "agent_model": "agent-model-a",
            "calibration": {"agreement": 0.9, "n": 20},
            "pass_threshold": 0.8,
        },
    }

    def setUp(self):
        self._old = os.environ.get("OKTIMAS_ALLOW_LLM")
        os.environ["OKTIMAS_ALLOW_LLM"] = "1"

    def tearDown(self):
        if self._old is None:
            os.environ.pop("OKTIMAS_ALLOW_LLM", None)
        else:
            os.environ["OKTIMAS_ALLOW_LLM"] = self._old

    def test_disabled_without_approval(self):
        os.environ.pop("OKTIMAS_ALLOW_LLM", None)
        ok, _s, reasons, _ = graders.grade_llm_judge(self.TASK, SolveResult(message="42"))
        self.assertFalse(ok)
        self.assertIn("OKTIMAS_ALLOW_LLM", reasons[0])

    def test_missing_judge_model_fails(self):
        task = {"grading": dict(self.TASK["grading"], judge_model="")}
        ok, _s, reasons, _ = graders.grade_llm_judge(task, SolveResult(message="42"))
        self.assertFalse(ok)
        self.assertIn("judge_model missing", reasons[0])

    def test_same_model_rejected(self):
        task = {"grading": dict(self.TASK["grading"], judge_model="agent-model-a")}
        ok, _s, reasons, _ = graders.grade_llm_judge(task, SolveResult(message="42"))
        self.assertFalse(ok)
        self.assertIn("must differ", reasons[0])

    def test_uncalibrated_judge_refused(self):
        task = {"grading": dict(self.TASK["grading"], calibration={"agreement": 0.5})}
        ok, _s, reasons, _ = graders.grade_llm_judge(task, SolveResult(message="42"))
        self.assertFalse(ok)
        self.assertIn("not calibrated", reasons[0])

    def test_judge_pass_and_fail(self):
        seen = {}

        def good(prompt, model):
            seen["model"] = model
            return '```json\n{"score": 0.95, "rationale": "correct"}\n```'

        ok, score, reasons, _ = graders.grade_llm_judge(
            self.TASK, SolveResult(message="42"), judge_fn=good)
        self.assertTrue(ok)
        self.assertEqual(score, 0.95)
        self.assertEqual(seen["model"], "judge-model-b")
        self.assertIn("judge: correct", reasons[0])

        def bad(prompt, model):
            return {"score": 0.2, "rationale": "wrong"}

        ok, score, reasons, _ = graders.grade_llm_judge(
            self.TASK, SolveResult(message="41"), judge_fn=bad)
        self.assertFalse(ok)
        self.assertEqual(score, 0.2)

    def test_bad_judge_output_fails_honestly(self):
        ok, _s, reasons, _ = graders.grade_llm_judge(
            self.TASK, SolveResult(message="42"), judge_fn=lambda p, m: "not json")
        self.assertFalse(ok)
        self.assertIn("judge output not JSON", reasons[0])

    def test_registered_via_fake_backend(self):
        old = graders._JUDGE_FN
        graders._JUDGE_FN = lambda p, m: {"score": 1.0, "rationale": "ok"}
        try:
            out = graders.run_grader(self.TASK, SolveResult(message="42"), None, None)
            self.assertTrue(out.passed)
            self.assertEqual(out.detail, "calibrated LLM judge")
        finally:
            graders._JUDGE_FN = old


if __name__ == "__main__":
    unittest.main()
