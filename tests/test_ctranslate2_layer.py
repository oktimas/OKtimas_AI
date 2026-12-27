# -*- coding: utf-8 -*-
"""Tests for brain.ctranslate2_layer — repo #12 (OpenNMT/CTranslate2 MIT)."""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest

_TMP = tempfile.mkdtemp(prefix="ct2_test_")
os.environ["OKTIMAS_CT2_DIR"] = _TMP

from brain import ctranslate2_layer as ct2  # noqa: E402


class CTranslate2Tests(unittest.TestCase):
    def setUp(self):
        ct2.clean("CLEAN ALL")
        self.model = "en-ur-small"

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(_TMP, ignore_errors=True)

    def _add(self, **kw):
        return ct2.model_add(self.model, **kw)

    # -- check/tokenizer -----------------------------------------------
    def test_check(self):
        r = ct2.tool_ctranslate2("check")
        self.assertTrue(r["ok"])
        self.assertEqual(r["license"], "MIT")

    def test_tokenize(self):
        r = ct2.tool_ctranslate2("tokenize", text="Hello, world!")
        self.assertEqual(r["tokens"], ["Hello", ",", "world", "!"])

    def test_tokenize_lower(self):
        self.assertEqual(ct2.tokenize("Hello WORLD", True),
                         ["hello", "world"])

    def test_detokenize(self):
        self.assertEqual(ct2.detokenize(["Hello", ",", "world", "!"]),
                         "Hello, world!")

    def test_tokenize_urdu(self):
        toks = ct2.tokenize("سلام، دنیا!")
        self.assertIn("سلام", toks)
        self.assertIn("،", toks)

    def test_tokenize_url_reject(self):
        r = ct2.tool_ctranslate2("tokenize", text="https://evil.test")
        self.assertFalse(r["ok"])

    # -- models --------------------------------------------------------
    def test_model_add(self):
        r = self._add()
        self.assertTrue(r["ok"] and r["created"])
        self.assertEqual(len(r["fingerprint"]), 24)

    def test_model_add_dup(self):
        self._add()
        r = self._add()
        self.assertTrue(r["ok"] and not r["created"])

    def test_model_add_bad_quant(self):
        r = ct2.tool_ctranslate2("model_add", model="x", quant="evil")
        self.assertFalse(r["ok"])

    def test_model_add_bad_name(self):
        r = ct2.tool_ctranslate2("model_add", model="../evil")
        self.assertFalse(r["ok"])

    def test_model_show(self):
        self._add()
        r = ct2.model_show(self.model)
        self.assertEqual(r["model"]["src"], "en")
        self.assertEqual(r["model"]["tgt"], "ur")

    def test_model_show_missing(self):
        r = ct2.tool_ctranslate2("model_show", model="none")
        self.assertFalse(r["ok"])

    def test_model_list(self):
        self._add()
        self.assertEqual(ct2.model_list()["count"], 1)

    def test_model_remove_guard(self):
        self._add()
        r = ct2.model_remove(self.model)
        self.assertFalse(r["ok"])

    def test_model_remove_ok(self):
        self._add()
        r = ct2.model_remove(self.model, "REMOVE " + self.model)
        self.assertTrue(r["ok"] and r["removed"])

    def test_quant_size_differs(self):
        small = ct2.model_add("int8m", quant="int8")["estimate_mb"]
        big = ct2.model_add("f32m", quant="float32")["estimate_mb"]
        self.assertGreater(big, small)

    # -- translation ---------------------------------------------------
    def test_translate_dry_run(self):
        self._add()
        r = ct2.tool_ctranslate2("translate", model=self.model,
                                 text="hello world", dry_run=True)
        self.assertTrue(r["ok"] and r["dry_run"])
        self.assertEqual(r["tokens"], 2)

    def test_translate_injectable(self):
        self._add()
        r = ct2.translate(self.model, "hello", translate_fn=lambda s: ["salaaam"])
        self.assertTrue(r["ok"])
        self.assertEqual(r["output"], "salaaam")
        self.assertFalse(r["cached"])

    def test_translate_cache(self):
        self._add()
        fn = lambda s: ["salaaam"]
        ct2.translate(self.model, "hello", translate_fn=fn)
        r = ct2.translate(self.model, "hello", translate_fn=lambda s: ["WRONG"])
        self.assertTrue(r["cached"])
        self.assertEqual(r["output"], "salaaam")

    def test_translate_missing_model(self):
        r = ct2.tool_ctranslate2("translate", model="none", text="hi")
        self.assertFalse(r["ok"])

    def test_translate_bad_beam(self):
        self._add()
        r = ct2.tool_ctranslate2("translate", model=self.model,
                                 text="hi", beam=0)
        self.assertFalse(r["ok"])

    def test_translate_bad_fn(self):
        self._add()
        r = ct2.tool_ctranslate2("translate", model=self.model, text="hi")
        # default fn returns '[translated] hi' — ok
        self.assertTrue(r["ok"])
        with self.assertRaises(ValueError):
            ct2.translate(self.model, "unique_uncached_text",
                          translate_fn=lambda s: [])

    def test_translate_batch(self):
        self._add()
        r = ct2.translate_batch(self.model, "one\ntwo\nthree",
                                translate_fn=lambda s: ["x"])
        self.assertTrue(r["ok"])
        self.assertEqual(r["count"], 3)
        self.assertEqual(r["batches"], 1)

    def test_translate_batch_empty(self):
        self._add()
        r = ct2.tool_ctranslate2("translate_batch", model=self.model, texts="")
        self.assertFalse(r["ok"])

    def test_benchmark(self):
        self._add()
        ticks = iter([0.0, 1.0])
        r = ct2.benchmark(self.model, "a b c", 10, clock=lambda: next(ticks))
        self.assertTrue(r["ok"])
        self.assertEqual(r["tokens_per_sec"], 30.0)

    # -- audit/stats/clean ---------------------------------------------
    def test_events_redacted(self):
        self._add()
        ct2._audit("sensitive", "sk-abcdefgh1234")
        joined = json.dumps(ct2.events(50)["events"])
        self.assertIn("MASKED", joined)
        self.assertNotIn("abcdefgh1234", joined)

    def test_stats(self):
        self._add()
        r = ct2.stats()
        self.assertEqual(r["models"], 1)
        self.assertEqual(r["upstream"], "OpenNMT/CTranslate2")

    def test_clean_guard(self):
        self._add()
        r = ct2.clean("yes")
        self.assertFalse(r["ok"])

    def test_dispatcher_never_raises(self):
        r = ct2.tool_ctranslate2("bogus")
        self.assertFalse(r["ok"])

    def test_command_handler(self):
        out = ct2.handle_ctranslate2_command(
            "ctranslate2 tokenize text=hello,world")
        self.assertTrue(json.loads(out)["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
