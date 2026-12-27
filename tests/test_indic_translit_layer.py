# -*- coding: utf-8 -*-
"""Tests for brain.indic_translit_layer — repos #48/#49."""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest

_TMP = tempfile.mkdtemp(prefix="indic_translit_test_")
os.environ["OKTIMAS_TRANSLIT_DIR"] = _TMP

from brain import indic_translit_layer as it  # noqa: E402


class IndicTranslitTests(unittest.TestCase):
    def setUp(self):
        it.clean("CLEAN ALL")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(_TMP, ignore_errors=True)

    def test_check(self):
        r = it.tool_indic_translit("check")
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["upstreams"]), 2)
        self.assertIn("urdu", r["scripts"])

    def test_romanize_devanagari(self):
        r = it.tool_indic_translit("romanize", text="नमस्ते", src="devanagari")
        self.assertTrue(r["ok"])
        self.assertEqual(r["output"], "namaste")

    def test_romanize_hindi_word(self):
        self.assertEqual(it.romanize("भारत", "devanagari"), "bhaarata")

    def test_romanize_urdu(self):
        out = it.romanize("سلام", "urdu")
        self.assertIn("s", out)

    def test_romanize_bengali(self):
        self.assertEqual(it.romanize("নমস্কার", "bengali"), "namaskaara")

    def test_romanize_tamil(self):
        self.assertEqual(it.romanize("வணக்கம்", "tamil"), "vanakkam")

    def test_romanize_telugu(self):
        self.assertEqual(it.romanize("నమస్తే", "telugu"), "namaste")

    def test_romanize_unknown_char_passthrough(self):
        self.assertEqual(it.romanize("नमस्ते 123", "devanagari"), "namaste 123")

    def test_deromanize_devanagari(self):
        out = it.deromanize("namaste", "devanagari")
        self.assertIn("न", out)

    def test_roundtrip_namaste(self):
        latin = it.romanize("नमस्ते", "devanagari")
        back = it.deromanize(latin, "devanagari")
        self.assertEqual(it.romanize(back, "devanagari"), latin)

    def test_translate_same_script(self):
        self.assertEqual(it.transliterate("नमस्ते", "devanagari", "devanagari"), "नमस्ते")

    def test_translate_cross_script(self):
        out = it.tool_indic_translit("transliterate", text="नमस्ते",
                                     src="devanagari", dst="bengali")
        self.assertTrue(r["ok"]) if False else None
        self.assertTrue(out["ok"])
        self.assertIn("ন", out["output"])

    def test_translate_to_latin(self):
        r = it.tool_indic_translit("convert", text="नमस्ते", src="devanagari", dst="latin")
        self.assertEqual(r["output"], "namaste")

    def test_bad_script(self):
        r = it.tool_indic_translit("romanize", text="abc", src="klingon")
        self.assertFalse(r["ok"])

    def test_bad_dst(self):
        r = it.tool_indic_translit("convert", text="abc", src="latin", dst="klingon")
        self.assertFalse(r["ok"])

    def test_url_reject(self):
        r = it.tool_indic_translit("romanize", text="https://evil.test")
        self.assertFalse(r["ok"])

    def test_batch(self):
        r = it.tool_indic_translit("batch", texts="नमस्ते\nभारत", src="devanagari")
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 2)
        self.assertEqual(r["results"][0]["output"], "namaste")

    def test_batch_empty(self):
        r = it.tool_indic_translit("batch", texts="")
        self.assertFalse(r["ok"])

    def test_rule_add_guard(self):
        r = it.tool_indic_translit("rule_add", src_char="ॐ", latin="om")
        self.assertFalse(r["ok"])

    def test_rule_add_ok(self):
        r = it.tool_indic_translit("rule_add", src_char="ॐ", latin="om",
                                   confirm="ADD RULE")
        self.assertTrue(r["ok"])

    def test_rule_affects_romanize(self):
        it.rule_add("ॐ", "om", "ADD RULE")
        self.assertIn("om", it.romanize("ॐ नमस्ते", "devanagari"))

    def test_rule_add_bad_char(self):
        r = it.tool_indic_translit("rule_add", src_char="ab", latin="x",
                                   confirm="ADD RULE")
        self.assertFalse(r["ok"])

    def test_rule_remove(self):
        it.rule_add("ॐ", "om", "ADD RULE")
        r = it.tool_indic_translit("rule_remove", src_char="ॐ",
                                   confirm="REMOVE RULE")
        self.assertTrue(r["ok"] and r["removed"])

    def test_rule_list(self):
        it.rule_add("ॐ", "om", "ADD RULE")
        r = it.rule_list()
        self.assertEqual(r["count"], 1)

    def test_events_redacted(self):
        it._audit("secret", "sk-abcdefgh1234")
        joined = json.dumps(it.events(50)["events"])
        self.assertIn("MASKED", joined)
        self.assertNotIn("abcdefgh1234", joined)

    def test_stats(self):
        r = it.stats()
        self.assertEqual(r["license"], "MIT")
        self.assertIn("tamil", r["scripts"])

    def test_clean_guard(self):
        r = it.clean("yes")
        self.assertFalse(r["ok"])

    def test_dispatcher_never_raises(self):
        r = it.tool_indic_translit("bogus")
        self.assertFalse(r["ok"])

    def test_command_handler(self):
        out = it.handle_indic_translit_command("indic_translit romanize src=devanagari text=नमस्ते")
        data = json.loads(out)
        self.assertTrue(data["ok"])
        self.assertEqual(data["output"], "namaste")


if __name__ == "__main__":
    unittest.main(verbosity=2)
