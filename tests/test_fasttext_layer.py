# -*- coding: utf-8 -*-
from __future__ import annotations
import os, shutil, tempfile, unittest, json
_TMP = tempfile.mkdtemp(prefix="fasttext_test_")
os.environ["OKTIMAS_FASTTEXT_DIR"] = _TMP
from brain import fasttext_layer as ft  # noqa: E402

SAMPLES = [
    {"text": "I love this great product", "label": "pos"},
    {"text": "amazing wonderful excellent", "label": "pos"},
    {"text": "very happy and good", "label": "pos"},
    {"text": "I hate this bad product", "label": "neg"},
    {"text": "terrible awful horrible", "label": "neg"},
    {"text": "very sad and bad", "label": "neg"},
]

class FastTextTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(_TMP, ignore_errors=True)

    def test_check(self):
        r = ft.tool_fasttext("check")
        self.assertTrue(r["ok"])
        self.assertIn("fastText", r["upstream"])

    def test_train_confirm_gate(self):
        r = ft.tool_fasttext("train", name="m1", samples=SAMPLES, confirm="no")
        self.assertFalse(r["ok"])

    def test_train_predict(self):
        r = ft.tool_fasttext("train", name="sent", samples=SAMPLES, confirm="CONFIRM", epochs=20)
        self.assertTrue(r["ok"])
        p = ft.tool_fasttext("predict", name="sent", text="this is wonderful and great")
        self.assertTrue(p["ok"])
        self.assertEqual(p["label"], "pos")
        self.assertGreater(p["prob"], 0.5)
        n = ft.tool_fasttext("predict", name="sent", text="awful terrible bad")
        self.assertEqual(n["label"], "neg")

    def test_embed_similarity(self):
        s = ft.tool_fasttext("similarity", a="cat dog", b="cat dog", dim=32)
        self.assertTrue(s["ok"])
        self.assertGreater(s["similarity"], 0.99)

    def test_embed_dim(self):
        r = ft.tool_fasttext("embed", text="hello world", dim=16)
        self.assertEqual(r["dim"], 16)
        self.assertEqual(len(r["vector"]), 16)

    def test_models_and_delete(self):
        ft.tool_fasttext("train", name="tmpdel", samples=SAMPLES, confirm="CONFIRM", epochs=5)
        r = ft.tool_fasttext("models")
        self.assertTrue(any(m["name"] == "tmpdel" for m in r["models"]))
        d = ft.tool_fasttext("model_delete", name="tmpdel", confirm="CONFIRM")
        self.assertTrue(d["ok"])
        self.assertFalse(ft.tool_fasttext("predict", name="tmpdel", text="x")["ok"])

    def test_bad_samples(self):
        r = ft.tool_fasttext("train", name="x", samples=[{"text":"a","label":"1"}], confirm="CONFIRM")
        self.assertFalse(r["ok"])

    def test_url_reject(self):
        r = ft.tool_fasttext("embed", text="https://evil.test")
        self.assertFalse(r["ok"])

    def test_events_redacted(self):
        ft._audit("k", "ghp_abcdefghijklmnop")
        self.assertNotIn("abcdefghijklmnop", str(ft.events(10)))

    def test_stats_clean(self):
        self.assertTrue(ft.stats()["ok"])
        self.assertTrue(ft.clean("CLEAN ALL")["ok"])

    def test_dispatcher_never_raises(self):
        self.assertFalse(ft.tool_fasttext("bogus")["ok"])

    def test_command_handler(self):
        out = ft.handle_fasttext_command("fasttext check")
        self.assertTrue(json.loads(out)["ok"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
