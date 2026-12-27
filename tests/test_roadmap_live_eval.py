"""Offline tests for the live research-eval adapter (no network calls)."""
from __future__ import annotations

import unittest

from roadmap import live_research_eval as live
from roadmap.research_eval import QUESTIONS


class ExtractionTests(unittest.TestCase):
    def test_answer_supports_json_and_plain_shapes(self):
        self.assertEqual(live.extract_answer({"answer": "  Water freezes at 0 Celsius "}),
                         "Water freezes at 0 Celsius")
        self.assertEqual(live.extract_answer("plain answer"), "plain answer")
        self.assertEqual(live.extract_answer(None), "")

    def test_sources_support_json_list_dict_and_text(self):
        result = {"sources": ["NIST speed of light", {"url": "https://example.org/x"}]}
        self.assertEqual(live.extract_sources(result),
                         ["NIST speed of light", "https://example.org/x"])
        text = "answer\nSource: NASA Apollo archive\nhttps://example.org/nile"
        self.assertEqual(live.extract_sources(text),
                         ["NASA Apollo archive", "https://example.org/nile"])

    def test_prompt_carries_run_id_for_cache_busting(self):
        prompt = live.build_prompt(QUESTIONS[0], "run-xyz")
        self.assertIn("run-xyz", prompt)
        self.assertIn(str(QUESTIONS[0]["question"]), prompt)


class LiveRunTests(unittest.TestCase):
    def test_injected_ask_scores_real_expected_answers(self):
        index = {"value": 0}

        def ask(prompt, json_mode=True):
            qid = QUESTIONS[index["value"]]["id"]
            index["value"] += 1
            return {
                "answer": QUESTIONS[index["value"] - 1]["expected"],
                "sources": [QUESTIONS[index["value"] - 1]["source_hint"]],
            }

        class FakeLLM:
            _health = {"GROQ": {"success": 20, "fail": 0, "score": 1.0}}
            _last_model = {"GROQ": "test-model"}

        result = live.run(llm=FakeLLM(), ask=ask, run_id="offline-test")
        self.assertEqual(result["mode"], "live_llm")
        self.assertTrue(result["network_calls"])
        self.assertEqual(result["question_count"], 20)
        self.assertEqual(result["responded"], 20)
        self.assertTrue(result["complete"])
        self.assertEqual(result["accuracy"], 1.0)
        self.assertEqual(result["citation_valid_rate"], 1.0)
        self.assertEqual(result["provider_health"]["GROQ"]["success"], 20)

    def test_exceptions_become_honest_unanswered_rows(self):
        def ask(prompt, json_mode=True):
            raise RuntimeError("offline boom")

        result = live.run(questions=QUESTIONS[:2], ask=ask, run_id="offline-error")
        self.assertEqual(result["responded"], 0)
        self.assertFalse(result["complete"])
        self.assertTrue(all(row["error"] for row in result["attempts"]))


if __name__ == "__main__":
    unittest.main()
