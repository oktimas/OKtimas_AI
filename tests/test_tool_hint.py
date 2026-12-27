"""Native tool hints + MasterBrain wiring."""

from __future__ import annotations

import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import tool_hint as th  # noqa: E402


class ToolHintTests(unittest.TestCase):
    def setUp(self):
        th.clear_cache()

    def test_video_requests_reach_openmontage(self):
        for text in ("make an explainer video about solar panels",
                     "create a promo video for my product",
                     "render a montage with voice over"):
            hint = th.tool_hint(text)
            self.assertIn("openmontage", hint, text)
            self.assertIn("openmontage(op='plan'", hint)

    def test_document_requests_reach_doc_extract(self):
        hint = th.tool_hint("extract text from this pdf page")
        self.assertIn("doc_extract", hint)

    def test_ordinary_chat_stays_quiet(self):
        for text in ("kya haal hai bhai", "thanks", "hi", "aaj mausam kaisa hai"):
            self.assertEqual(th.tool_hint(text), "", text)

    def test_noise_is_not_a_match(self):
        # single keyword alone must not trigger a suggestion
        self.assertEqual(th.tool_hint("video"), "")

    def test_cache_and_robustness(self):
        first = th.tool_hint("make an explainer video about solar panels")
        self.assertEqual(first, th.tool_hint("make an explainer video about solar panels"))
        for weird in (None, 3, "", "   ", "x" * 5000):
            self.assertEqual(th.tool_hint(weird), "")

    def test_suggest_returns_scored_rows(self):
        rows = th.suggest("create a promo video for my product")
        self.assertTrue(rows)
        self.assertEqual(rows[0]["tool"], "openmontage")
        self.assertGreaterEqual(rows[0]["hits"], 2)


class MasterBrainNativeHintTests(unittest.TestCase):
    def _prompt_for(self, command):
        import brain.master_brain as mb
        captured = {}

        def fake_ask(prompt):
            captured["prompt"] = prompt
            return {"understood": "t", "is_question": False, "steps": [], "answer": "ok"}

        with mock.patch.object(mb, "universal_llm", mock.Mock(ask=fake_ask)):
            mb.MasterBrain().think(command)
        return captured.get("prompt", "")

    def test_prompt_contains_native_tool_block_for_video(self):
        prompt = self._prompt_for("make an explainer video about solar panels")
        self.assertIn("[NATIVE TOOL", prompt)
        self.assertIn("openmontage", prompt)
        self.assertIn("13. [NATIVE TOOL]", prompt)

    def test_prompt_clean_for_chat(self):
        prompt = self._prompt_for("kya haal hai bhai")
        self.assertNotIn("[NATIVE TOOL —", prompt)
        self.assertIn("13. [NATIVE TOOL]", prompt)   # rule text only


if __name__ == "__main__":
    unittest.main(verbosity=2)
