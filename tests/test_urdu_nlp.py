"""Urdu NLP layer tests — urduhack/lingua/langdetect/IndicXlit patterns."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import urdu_nlp as un


class DetectTests(unittest.TestCase):
    def test_urdu_script_detected(self):
        d = un.detect_language("یہ ایک اردو جملہ ہے")
        self.assertEqual(d["lang"], "urdu")
        self.assertIn("Urdu", d["verdict"])

    def test_roman_urdu_detected(self):
        d = un.detect_language("salaam dost aap kaise ho aaj kaam karo")
        self.assertEqual(d["lang"], "latin")
        self.assertIn("Roman Urdu", d["verdict"])

    def test_english_latin(self):
        d = un.detect_language("The quick brown fox jumps over lazy dogs")
        self.assertEqual(d["lang"], "latin")
        self.assertEqual(d["verdict"], "English/Latin")

    def test_empty(self):
        d = un.detect_language("")
        self.assertEqual(d["lang"], "empty")

    def test_mixed_urdu_latin(self):
        d = un.detect_language("یہ mixed text hai")
        self.assertIn("lang", d)
        self.assertTrue(d["ratios"])


class NormalizeTests(unittest.TestCase):
    def test_space_collapse(self):
        r = un.normalize_urdu("سلام    کیسے   ہو")
        self.assertEqual(r, "سلام کیسے ہو")

    def test_punct_spacing(self):
        r = un.normalize_urdu("کیا حال ہے۔اللہ حافظ")
        self.assertIn("۔ اللہ", r)

    def test_tatweel_removed(self):
        r = un.normalize_urdu("سلامـــ علیکم")
        self.assertNotIn("\u0640", r)

    def test_diacritics_strip(self):
        r = un.strip_diacritics("مُحمَّد")
        self.assertNotIn("\u064F", r)
        self.assertIn("م", r)


class TokenTests(unittest.TestCase):
    def test_urdu_tokens(self):
        toks = un.tokenize("یہ اردو ہے 123 ok")
        self.assertIn("یہ", toks)
        self.assertIn("اردو", toks)
        self.assertIn("123", toks)
        self.assertIn("ok", toks)

    def test_empty_tokens(self):
        self.assertEqual(un.tokenize(""), [])
        r = un.urdu_tokens_report("")
        self.assertIn("❌", r)

    def test_report_counts(self):
        r = un.urdu_tokens_report("یہ اردو ہے hello world")
        self.assertIn("urdu", r)
        self.assertIn("latin", r)


class TranslitTests(unittest.TestCase):
    def test_common_words_map(self):
        r = un.roman_to_urdu("salaam dost kaise ho")
        self.assertIn("سلام", r)
        self.assertIn("دوست", r)
        self.assertIn("کیسے", r)

    def test_unknown_words_pass_through(self):
        r = un.roman_to_urdu("salaam zzzxyz")
        self.assertIn("سلام", r)
        self.assertIn("zzzxyz", r)

    def test_report_shows_coverage(self):
        r = un.translit_report("salaam dost")
        self.assertIn("Mapped 2/2", r)

    def test_punctuation_preserved(self):
        r = un.roman_to_urdu("salaam! kaise ho?")
        self.assertIn("سلام!", r)


class DispatcherTests(unittest.TestCase):
    def test_non_urdu_returns_none(self):
        self.assertIsNone(un.handle_urdu_command("aos hire z"))
        self.assertIsNone(un.handle_urdu_command("crew create x"))

    def test_empty_text_rejected(self):
        self.assertIn("❌", un.handle_urdu_command("urdu detect"))
        self.assertIn("❌", un.handle_urdu_command("urdu tokens"))

    def test_subcommands(self):
        self.assertIn("Urdu", un.handle_urdu_command("urdu detect یہ اردو ہے"))
        self.assertIn("Roman Urdu", un.handle_urdu_command(
            "urdu detect salaam dost kaise ho"))
        self.assertIn("Normalized", un.handle_urdu_command("urdu normalize سلام"))
        self.assertIn("Tokens", un.handle_urdu_command("urdu tokens یہ اردو"))

    def test_unknown_subcommand(self):
        r = un.handle_urdu_command("urdu bogus stuff")
        self.assertIn("urdu commands", r)


if __name__ == "__main__":
    unittest.main()
