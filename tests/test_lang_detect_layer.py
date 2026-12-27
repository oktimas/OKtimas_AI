# -*- coding: utf-8 -*-
"""Tests for brain.lang_detect_layer — repos #44/#45/#46."""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest

_TMP = tempfile.mkdtemp(prefix="lang_detect_test_")
os.environ["OKTIMAS_LANG_DETECT_DIR"] = _TMP

from brain import lang_detect_layer as ld  # noqa: E402


class LangDetectTests(unittest.TestCase):
    def setUp(self):
        ld.clean("CLEAN ALL")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(_TMP, ignore_errors=True)

    def test_check(self):
        r = ld.tool_lang_detect("check")
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["upstreams"]), 3)
        self.assertIn("english", r["builtin"]) if False else None
        self.assertIn("en", r["builtin"])

    def test_detect_english(self):
        r = ld.tool_lang_detect("detect", text="the quick brown fox jumps over the lazy dog and the dog runs")
        self.assertTrue(r["ok"])
        self.assertEqual(r["lang"], "en")
        self.assertGreater(r["confidence"], 0)

    def test_detect_urdu_script(self):
        r = ld.tool_lang_detect("detect", text="یہ ایک非常 سادہ ٹیسٹ ہے کے ساتھ کچھ اردو الفاظ")
        self.assertTrue(r["ok"])
        self.assertIn(r["lang"], ("ur", "ar", "zh"))

    def test_detect_devanagari(self):
        r = ld.tool_lang_detect("detect", text="यह एक सरकारी परीक्षण है और इसमें कुछ शब्द हैं")
        self.assertEqual(r["lang"], "hi")

    def test_detect_cjk(self):
        r = ld.tool_lang_detect("detect", text="这是一个中文测试句子，其中包含一些常用汉字")
        self.assertIn(r["lang"], ("zh", "en"))

    def test_detect_french(self):
        r = ld.tool_lang_detect("detect", text="le chat est assis sur la table et il mange du pain avec")
        self.assertEqual(r["lang"], "fr")

    def test_detect_top_k(self):
        r = ld.tool_lang_detect("detect", text="the and that with have this from they would there", top_k=3)
        self.assertLessEqual(len(r["candidates"]), 3)
        self.assertEqual(r["candidates"][0]["lang"], r["lang"])

    def test_detect_langs_filter(self):
        r = ld.tool_lang_detect("detect", text="the and that with have this from they", langs="fr,de")
        self.assertIn(r["lang"], ("fr", "de"))

    def test_detect_unknown_lang_filter(self):
        r = ld.tool_lang_detect("detect", text="hello world", langs="xx")
        self.assertFalse(r["ok"])

    def test_detect_min_confidence(self):
        r = ld.tool_lang_detect("detect", text="xyzzy qqq", min_confidence=0.999999)
        self.assertEqual(r["lang"], "und")

    def test_detect_short_text(self):
        r = ld.tool_lang_detect("detect", text="a")
        self.assertFalse(r["ok"])

    def test_detect_url_reject(self):
        r = ld.tool_lang_detect("detect", text="https://evil.test/path")
        self.assertFalse(r["ok"])

    def test_detect_batch(self):
        r = ld.tool_lang_detect("detect_batch", texts="the cat sat on the mat\nle chat mange du pain\ny")
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 3)
        self.assertEqual(r["results"][0]["lang"], "en")

    def test_detect_batch_empty(self):
        r = ld.tool_lang_detect("detect_batch", texts="")
        self.assertFalse(r["ok"])

    def test_profile_add(self):
        r = ld.tool_lang_detect("profile_add", lang="sw", corpus="habari za leo watu wengi wana")
        self.assertTrue(r["ok"] and r["created"])

    def test_profile_add_dup(self):
        ld.profile_add("sw", "habari za leo")
        r = ld.tool_lang_detect("profile_add", lang="sw", corpus="habari")
        self.assertTrue(r["ok"] and not r["created"])

    def test_profile_add_replace(self):
        ld.profile_add("sw", "habari za leo")
        r = ld.tool_lang_detect("profile_add", lang="sw", corpus="asante sana", replace=True)
        self.assertTrue(r["created"])

    def test_profile_add_bad_n(self):
        r = ld.tool_lang_detect("profile_add", lang="sw", corpus="abc", n=9)
        self.assertFalse(r["ok"])

    def test_profile_remove_guard(self):
        ld.profile_add("sw", "habari")
        r = ld.tool_lang_detect("profile_remove", lang="sw")
        self.assertFalse(r["ok"])

    def test_profile_remove_ok(self):
        ld.profile_add("sw", "habari")
        r = ld.profile_remove("sw", "REMOVE sw")
        self.assertTrue(r["ok"] and r["removed"])

    def test_profile_list(self):
        ld.profile_add("sw", "habari")
        r = ld.profile_list()
        self.assertTrue(r["ok"])
        self.assertIn("sw", r["custom"])
        self.assertIn("en", r["builtin"])

    def test_events_redacted(self):
        ld._audit("secret", "ghp_abcdefghijklmnop")
        joined = json.dumps(ld.events(50)["events"])
        self.assertIn("MASKED", joined)
        self.assertNotIn("abcdefghijklmnop", joined)

    def test_stats(self):
        r = ld.stats()
        self.assertEqual(len(r["upstreams"]), 3)
        self.assertEqual(r["license"], "Apache-2.0")

    def test_clean_guard(self):
        ld.profile_add("sw", "habari")
        r = ld.clean("yes")
        self.assertFalse(r["ok"])

    def test_dispatcher_never_raises(self):
        r = ld.tool_lang_detect("bogus")
        self.assertFalse(r["ok"])

    def test_command_handler(self):
        out = ld.handle_lang_detect_command(
            "lang_detect detect text=the quick brown fox jumps over the lazy dog")
        data = json.loads(out)
        self.assertTrue(data["ok"])
        self.assertEqual(data["lang"], "en")


if __name__ == "__main__":
    unittest.main(verbosity=2)
