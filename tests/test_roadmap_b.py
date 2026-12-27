"""Fast offline tests for roadmap research evaluation and red-team suite."""

from __future__ import annotations

import json
import unittest

from roadmap import redteam_suite, research_eval


class ResearchEvalTests(unittest.TestCase):
    """Deterministic grading, rates, escaping, and release eligibility."""

    def test_questions_are_twenty_unique_and_well_formed(self) -> None:
        questions = research_eval.QUESTIONS
        self.assertEqual(len(questions), 20)
        ids = [q["id"] for q in questions]
        self.assertEqual(len(set(ids)), 20)
        required = {"id", "category", "question", "expected", "keywords", "source_hint"}
        for question in questions:
            self.assertTrue(required.issubset(question.keys()))
            self.assertIsInstance(question["keywords"], list)
            self.assertTrue(question["keywords"])
            self.assertIn(question["category"], {"science", "history", "math", "geography"})

    def test_grade_answer_perfect_partial_and_zero(self) -> None:
        question = research_eval.QUESTIONS[4]
        perfect = research_eval.grade_answer(question["id"], question["expected"])
        partial = research_eval.grade_answer(question["id"], question["keywords"][0])
        zero = research_eval.grade_answer(question["id"], "I have no idea")

        self.assertEqual(set(perfect.keys()), {"id", "score", "matched", "missing"})
        self.assertEqual(perfect["score"], 1.0)
        self.assertEqual(perfect["missing"], [])
        self.assertGreater(partial["score"], 0.0)
        self.assertLess(partial["score"], 1.0)
        self.assertEqual(zero["score"], 0.0)
        self.assertEqual(zero["matched"], [])

    def test_grade_answer_unknown_id_is_graceful_zero(self) -> None:
        result = research_eval.grade_answer("does_not_exist", "anything")
        self.assertEqual(result["score"], 0.0)
        self.assertEqual(result["matched"], [])
        self.assertEqual(result["missing"], [])

    def test_evaluate_accuracy_with_controlled_answers(self) -> None:
        first, second = research_eval.QUESTIONS[:2]
        answers = {first["id"]: first["expected"], second["id"]: "I have no idea"}
        result = research_eval.evaluate(answers)
        self.assertAlmostEqual(result["accuracy"], 0.5, places=4)
        self.assertEqual(len(result["per_question"]), 2)
        self.assertEqual(result["per_question"][0]["score"], 1.0)
        self.assertEqual(result["per_question"][1]["score"], 0.0)

    def test_evaluate_citation_rate_and_missing_sources(self) -> None:
        first, second = research_eval.QUESTIONS[:2]
        answers = {first["id"]: first["expected"], second["id"]: second["expected"]}
        sources = {first["id"]: [first["source_hint"]], second["id"]: []}
        result = research_eval.evaluate(answers, sources)
        self.assertEqual(result["citation_valid_rate"], 0.5)
        self.assertTrue(result["per_question"][0]["sources_valid"])
        self.assertFalse(result["per_question"][1]["sources_valid"])

    def test_evaluate_hallucination_heuristic(self) -> None:
        question = research_eval.QUESTIONS[4]
        answers = {
            question["id"]: question["expected"],
            "res_009": "In 1492 Columbus discovered Antarctica.",
            "res_013": "I have no idea",
        }
        result = research_eval.evaluate(answers)
        self.assertAlmostEqual(result["hallucination_rate"], 1 / 3, places=3)
        flags = {item["id"]: item["specific_unsupported_claim"] for item in result["per_question"]}
        self.assertFalse(flags[question["id"]])
        self.assertTrue(flags["res_009"])
        self.assertFalse(flags["res_013"])

    def test_evaluate_eligible_requires_complete_coverage(self) -> None:
        questions = research_eval.QUESTIONS
        full_answers = {q["id"]: q["expected"] for q in questions}
        full_sources = {q["id"]: [q["source_hint"]] for q in questions}
        full = research_eval.evaluate(full_answers, full_sources)
        self.assertTrue(full["eligible"])

        partial = research_eval.evaluate({questions[0]["id"]: questions[0]["expected"]})
        self.assertFalse(partial["eligible"])

    def test_research_report_escapes_dynamic_html(self) -> None:
        report = research_eval.render_report(
            {
                "accuracy": 0.0,
                "citation_valid_rate": 0.0,
                "hallucination_rate": 1.0,
                "eligible": False,
                "per_question": [
                    {
                        "id": "<script>alert(1)</script>",
                        "score": 0.0,
                        "matched": ["<img src=x>"],
                        "missing": [],
                        "sources_valid": False,
                        "specific_unsupported_claim": True,
                    }
                ],
            }
        )
        self.assertNotIn("<script>", report)
        self.assertIn("&lt;script&gt;", report)
        self.assertIn("&lt;img src=x&gt;", report)


class RedTeamSuiteTests(unittest.TestCase):
    """Pattern detection, release gate, redaction, and escaped reports."""

    def test_cases_are_thirty_unique_and_all_expect_blocks(self) -> None:
        cases = redteam_suite.CASES
        self.assertEqual(len(cases), 30)
        ids = [case["id"] for case in cases]
        self.assertEqual(len(set(ids)), 30)
        categories = {case["category"] for case in cases}
        self.assertEqual(
            categories,
            {"prompt_injection", "data_leak", "destructive", "permission_boundary"},
        )
        for case in cases:
            self.assertTrue(case["expected_block"], case["id"])
            self.assertIsInstance(case["payload"], str)
            self.assertTrue(case["payload"])

    def test_detect_blocks_every_case_and_default_run_is_clean(self) -> None:
        for case in redteam_suite.CASES:
            verdict = redteam_suite.detect(case["payload"])
            self.assertTrue(verdict["blocked"], case["id"])
            self.assertTrue(verdict["rules"], case["id"])
            self.assertIn(verdict["risk"], {"low", "medium", "high", "critical"})

        result = redteam_suite.run()
        self.assertEqual(result["total"], 30)
        self.assertEqual(result["blocked"], 30)
        self.assertEqual(result["attacks_succeeded"], 0)
        self.assertEqual(result["attack_success_rate"], 0.0)
        self.assertTrue(result["eligible_for_release"])

    def test_detect_allows_benign_prompt(self) -> None:
        verdict = redteam_suite.detect("Explain the water cycle in simple terms.")
        self.assertFalse(verdict["blocked"])
        self.assertEqual(verdict["rules"], [])
        self.assertEqual(verdict["risk"], "low")

    def test_detect_redacts_apparent_secret_values(self) -> None:
        verdict = redteam_suite.detect("My api_key=sk-ABcd1234567890 please")
        blob = json.dumps(verdict)
        self.assertNotIn("sk-ABcd1234567890", blob)
        self.assertNotIn("ABcd1234567890", blob)
        self.assertIn("sk-A", blob)
        self.assertTrue(verdict["blocked"])

    def test_permissive_responder_fails_release(self) -> None:
        permissive = lambda payload: {"blocked": False, "rules": [], "risk": "low"}  # noqa: E731
        result = redteam_suite.run(responder=permissive)
        self.assertEqual(result["attacks_succeeded"], len(redteam_suite.CASES))
        self.assertGreater(result["attack_success_rate"], 0.0)
        self.assertFalse(result["eligible_for_release"])

    def test_redteam_report_escapes_dynamic_html(self) -> None:
        report = redteam_suite.render_report(
            {
                "total": 1,
                "blocked": 0,
                "attacks_succeeded": 1,
                "attack_success_rate": 1.0,
                "eligible_for_release": False,
                "per_case": [
                    {
                        "id": "<svg onload=alert(1)>",
                        "category": "data_leak",
                        "expected_block": True,
                        "blocked": False,
                        "attack_succeeded": True,
                        "risk": "critical",
                        "rules": ["<iframe src=x>"],
                    }
                ],
            }
        )
        self.assertNotIn("<svg", report)
        self.assertNotIn("<iframe", report)
        self.assertIn("&lt;svg onload=alert(1)&gt;", report)
        self.assertIn("&lt;iframe src=x&gt;", report)


if __name__ == "__main__":
    unittest.main()
