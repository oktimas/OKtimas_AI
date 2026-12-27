"""Translation layer tests — Opus-MT/IndicTrans2/fairseq patterns."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import translation_layer as tl


class DetectTests(unittest.TestCase):
    def test_urdu_script(self):
        self.assertEqual(tl.detect_lang("یہ اردو ہے"), "ur")

    def test_roman_urdu(self):
        self.assertEqual(tl.detect_lang("salaam dost kaise ho"), "roman-urdu")

    def test_english(self):
        self.assertEqual(tl.detect_lang("hello world this is fine"), "en")


class PhraseTests(unittest.TestCase):
    def test_sentence_map(self):
        r = tl.phrase_translate("kya haal hai")
        self.assertEqual(r, "کیا حال ہے")

    def test_word_fallback(self):
        r = tl.phrase_translate("salaam dost")
        self.assertIn("سلام", r)


class TranslateTests(unittest.TestCase):
    def test_same_lang_noop(self):
        # English text + explicit target=en → same → no-op
        with patch.object(tl, "detect_lang", return_value="en"), \
             patch.object(tl, "llm_translate", return_value=None):
            r = tl.translate("plain english text only", "en", _explicit=True)
        self.assertIn("same hain", r)

    def test_roman_to_urdu_offline(self):
        with patch.object(tl, "llm_translate", return_value=None):
            r = tl.translate("kya haal hai")
        self.assertIn("phrase-map", r)
        self.assertIn("کیا حال ہے", r)

    def test_llm_translate_used(self):
        with patch.object(tl, "detect_lang", return_value="roman-urdu"), \
             patch.object(tl, "llm_translate",
                          return_value="آپ کیسے ہو؟"):
            r = tl.translate("aap kaise ho")
        self.assertIn("LLM", r)
        self.assertIn("آپ کیسے ہو", r)

    def test_explicit_target(self):
        with patch.object(tl, "detect_lang", return_value="en"), \
             patch.object(tl, "llm_translate",
                          return_value="Hola, ¿cómo estás?"):
            r = tl.translate("hello world", "es")
        self.assertIn("en → es", r)

    def test_too_short_rejected(self):
        self.assertIn("❌", tl.translate("h"))

    def test_llm_fail_no_match_reports(self):
        with patch.object(tl, "detect_lang", return_value="fr"), \
             patch.object(tl, "llm_translate", return_value=None):
            r = tl.translate("bonjour le monde magnifique")
        self.assertIn("❌", r)


class PairsTests(unittest.TestCase):
    def test_pairs_view(self):
        r = tl.pairs_view()
        for pair in ("ur", "en", "roman-urdu"):
            self.assertIn(pair, r)
        self.assertIn("Supported", r)

    def test_stats_track(self):
        with patch.object(tl, "STATE_FILE",
                          str(Path(tempfile.gettempdir()) / "tr_test.json")):
            with patch.object(tl, "detect_lang", return_value="roman-urdu"), \
                 patch.object(tl, "llm_translate", return_value=None):
                tl.translate("kya haal hai")
            s = tl._load()
            self.assertGreaterEqual(s["translations"], 1)


class DispatcherTests(unittest.TestCase):
    def test_non_translate_returns_none(self):
        self.assertIsNone(tl.handle_translate_command("aos hire z"))
        self.assertIsNone(tl.handle_translate_command("crew create x"))

    def test_pairs_route(self):
        r = tl.handle_translate_command("translate pairs")
        self.assertIn("Supported", r)

    def test_to_route(self):
        with patch.object(tl, "detect_lang", return_value="en"), \
             patch.object(tl, "llm_translate", return_value="Bonjour"):
            r = tl.handle_translate_command("translate to fr hello")
        self.assertIn("Bonjour", r)


if __name__ == "__main__":
    import tempfile
    unittest.main()
