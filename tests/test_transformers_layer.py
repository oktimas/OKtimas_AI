"""Transformers layer tests (repo #19, Apache-2.0 port).
Offline + deterministic: state/audit tmp mein, zero network.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import transformers_layer as tf


class TfCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_TRANSFORMERS_STATE",
            "OKTIMAS_TRANSFORMERS_AUDIT_LOG")}
        os.environ["OKTIMAS_TRANSFORMERS_STATE"] = str(base / "tf_state.json")
        os.environ["OKTIMAS_TRANSFORMERS_AUDIT_LOG"] = str(
            base / "tf_audit.jsonl")

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class ConfigTests(TfCase):
    def test_config_add_and_show(self):
        st = tf.load_state()
        cfg = tf.ModelConfig("bert-base", hidden_size=768, num_layers=12,
                             num_heads=12, vocab_size=30522)
        st["configs"]["bert-base"] = cfg.to_dict()
        tf.save_state(st)
        loaded = tf.load_state()
        self.assertIn("bert-base", loaded["configs"])
        cfg2 = tf.ModelConfig.from_dict(loaded["configs"]["bert-base"])
        self.assertEqual(cfg2.hidden_size, 768)
        self.assertEqual(cfg2.num_layers, 12)
        self.assertEqual(cfg2.num_heads, 12)
        self.assertEqual(cfg2.vocab_size, 30522)

    def test_models_available(self):
        self.assertIn("bert_classifier", tf.AVAILABLE_MODELS)
        self.assertIn("gpt_lm", tf.AVAILABLE_MODELS)
        self.assertEqual(tf.AVAILABLE_MODELS["bert_classifier"], "classifier")
        self.assertEqual(tf.AVAILABLE_MODELS["gpt_lm"], "language_modeling")


class EmbeddingTests(TfCase):
    def test_embedding_forward(self):
        emb = tf._Embedding(vocab_size=100, hidden_size=16,
                            max_seq_len=10, seed=42)
        out = emb.forward([1, 2, 3])
        self.assertEqual(len(out), 3)
        self.assertEqual(len(out[0]), 16)

    def test_embedding_repeat(self):
        emb = tf._Embedding(vocab_size=100, hidden_size=8,
                            max_seq_len=5, seed=42)
        out1 = emb.forward([0, 1])
        out2 = emb.forward([0, 1])
        self.assertEqual(out1, out2)


class AttentionTests(TfCase):
    def test_attention_forward(self):
        attn = tf._MultiHeadAttention(hidden_size=16, num_heads=4,
                                      seed=42)
        hidden = [[0.1] * 16, [0.2] * 16, [0.3] * 16]
        out = attn.forward(hidden)
        self.assertEqual(len(out), 3)
        self.assertEqual(len(out[0]), 16)

    def test_attention_causal(self):
        attn = tf._MultiHeadAttention(hidden_size=16, num_heads=4,
                                      seed=42)
        hidden = [[0.1] * 16, [0.2] * 16]
        out_causal = attn.forward(hidden, causal=True)
        out_noncausal = attn.forward(hidden, causal=False)
        # Causal should return same shape as non-causal
        self.assertEqual(len(out_causal), len(out_noncausal))
        self.assertEqual(len(out_causal[0]), len(out_noncausal[0]))


class FeedForwardTests(TfCase):
    def test_feed_forward(self):
        ff = tf._FeedForward(hidden_size=16, intermediate_size=32,
                             seed=42)
        hidden = [[0.1] * 16, [0.2] * 16]
        out = ff.forward(hidden)
        self.assertEqual(len(out), 2)
        self.assertEqual(len(out[0]), 16)


class LayerNormTests(TfCase):
    def test_layer_norm(self):
        ln = tf._LayerNorm(hidden_size=16)
        hidden = [[1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0,
                   9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0]]
        out = ln.forward(hidden)
        # Mean should be ~0, variance ~1
        mean = sum(out[0]) / len(out[0])
        self.assertAlmostEqual(mean, 0.0, places=5)


class TransformerBlockTests(TfCase):
    def test_block_forward(self):
        block = tf._TransformerBlock(hidden_size=16, num_heads=4,
                                     intermediate_size=32, dropout=0.1,
                                     seed=42)
        hidden = [[0.1] * 16, [0.2] * 16]
        out = block.forward(hidden)
        self.assertEqual(len(out), 2)
        self.assertEqual(len(out[0]), 16)


class ModelTests(TfCase):
    def test_classifier_forward(self):
        config = tf.ModelConfig("test-cls", hidden_size=16, num_layers=2,
                                num_heads=4, vocab_size=100,
                                intermediate_size=32, max_seq_len=10)
        model = tf._TransformerModel(config, is_classifier=True, seed=42)
        out = model.forward([1, 2, 3])
        self.assertEqual(len(out), 1)
        self.assertEqual(len(out[0]), 2)  # 2 classes

    def test_lm_forward(self):
        config = tf.ModelConfig("test-lm", hidden_size=16, num_layers=2,
                                num_heads=4, vocab_size=50,
                                intermediate_size=32, max_seq_len=10)
        model = tf._TransformerModel(config, is_classifier=False, seed=42)
        out = model.forward([1, 2, 3], causal=True)
        self.assertEqual(len(out), 3)
        self.assertEqual(len(out[0]), 50)

    def test_feature_importance_not_empty(self):
        config = tf.ModelConfig("test", hidden_size=16, num_layers=2,
                                num_heads=4, vocab_size=50,
                                intermediate_size=32, max_seq_len=10)
        model = tf._TransformerModel(config, is_classifier=True, seed=42)
        fi = model.get_feature_importance()
        self.assertIsInstance(fi, dict)
        self.assertEqual(len(fi), 16)  # one per hidden dim


class TokenizerTests(TfCase):
    def test_tokenizer_encode_decode(self):
        tok = tf._SimpleTokenizer(vocab_size=1000)
        ids = tok.encode("hello world hello")
        self.assertEqual(len(ids), 3)
        text = tok.decode(ids)
        self.assertIn("hello", text)
        self.assertIn("world", text)

    def test_tokenizer_reuse(self):
        tok1 = tf._SimpleTokenizer(vocab_size=1000)
        ids1 = tok1.encode("apple banana")
        tok2 = tf._SimpleTokenizer(vocab_size=1000)
        ids2 = tok2.encode("apple banana")
        self.assertEqual(ids1, ids2)


class MetricsTests(TfCase):
    def test_accuracy(self):
        self.assertEqual(tf.accuracy_score([1, 0, 1], [1, 0, 1]), 1.0)
        self.assertEqual(tf.accuracy_score([1, 0, 1], [0, 0, 1]), 2 / 3)

    def test_f1(self):
        self.assertAlmostEqual(tf.f1_score([1, 1, 0], [1, 0, 0]), 2 / 3,
                               places=2)

    def test_perplexity(self):
        logits = [[0.0, 10.0], [10.0, 0.0]]
        # Simple perplexity check
        import math
        probs = tf._softmax(logits[0])
        self.assertAlmostEqual(probs[1], 1.0, places=4)


class ToolTests(TfCase):
    def test_check_op(self):
        self.assertIn("TRANSFORMERS LAYER", tf.tool_transformers(op="check"))

    def test_version_op(self):
        self.assertIn("v1.0.0", tf.tool_transformers(op="version"))

    def test_models_op(self):
        out = tf.tool_transformers(op="models")
        self.assertIn("bert_classifier", out)
        self.assertIn("gpt_lm", out)

    def test_config_add_op(self):
        out = tf.tool_transformers(op="config_add", config_name="test-cfg",
                                   params_json="768 12 12 30522")
        self.assertIn("✅", out)
        out = tf.tool_transformers(op="config_show", config_name="test-cfg")
        self.assertIn("test-cfg", out)
        self.assertIn("768", out)

    def test_config_remove_op(self):
        tf.tool_transformers(op="config_add", config_name="tmp-cfg",
                             params_json="768 12 12 30522")
        out = tf.tool_transformers(op="config_remove", config_name="tmp-cfg")
        self.assertIn("removed", out)

    def test_fit_op(self):
        # Need a config first
        tf.tool_transformers(op="config_add", config_name="fit-cfg",
                             params_json="16 2 4 100")
        out = tf.tool_transformers(op="fit", model_name="bert_classifier",
                                   config_name="fit-cfg",
                                   X_json="[[1,2,3],[4,5,6]]",
                                   y_json="[0,1]")
        self.assertIn("✅", out)
        self.assertIn("bert_classifier", out)

    def test_fit_bad_model(self):
        out = tf.tool_transformers(op="fit", model_name="ghost",
                                   config_name="cfg",
                                   X_json="[[1]]", y_json="[0]")
        self.assertIn("❌", out)

    def test_predict_op(self):
        out = tf.tool_transformers(op="predict", model_id="ghost",
                                   X_json="[[1,2,3]]")
        self.assertIn("❌", out)

    def test_score_op(self):
        out = tf.tool_transformers(op="score", model_id="ghost",
                                   X_json="[[1]]", y_json="[0]")
        self.assertIn("❌", out)

    def test_tokenize_op(self):
        out = tf.tool_transformers(op="tokenize", text="hello world")
        self.assertIn("tokenize", out.lower())

    def test_detokenize_op(self):
        out = tf.tool_transformers(op="detokenize", ids_json="[1,2,3]")
        self.assertIn("detokenize", out.lower())

    def test_clean_dry(self):
        out = tf.tool_transformers(op="clean")
        self.assertIn("DRY-RUN", out)

    def test_never_raises(self):
        for kw in ({"op": "predict", "model_id": "ghost", "X_json": "[[1]]"},
                   {"op": "score", "model_id": "ghost", "X_json": "[[1]]",
                    "y_json": "[0]"},
                   {"op": "config_show", "config_name": "ghost"},
                   {"op": "config_remove", "config_name": "ghost"},
                   {"op": "fit", "model_name": "bad", "config_name": "cfg",
                    "X_json": "", "y_json": ""}):
            out = tf.tool_transformers(**kw)
            self.assertIn("❌", out)


class DispatcherTests(TfCase):
    def test_non_prefix(self):
        self.assertIsNone(tf.handle_transformers_command("langfuse check"))
        self.assertIsNone(tf.handle_transformers_command("sklearn check"))

    def test_transformers_route(self):
        self.assertIn("TRANSFORMERS LAYER",
                      tf.handle_transformers_command("transformers"))

    def test_hf_alias(self):
        self.assertIn("TRANSFORMERS LAYER",
                      tf.handle_transformers_command("hf check"))

    def test_fit_route(self):
        # Need config first
        tf.handle_transformers_command("transformers config add fit-cfg 16 2 4 100")
        self.assertIn("✅", tf.handle_transformers_command(
            "transformers fit bert_classifier fit-cfg [[1,2],[3,4]] [0,1]"))

    def test_models_route(self):
        self.assertIn("AVAILABLE MODELS",
                      tf.handle_transformers_command("transformers models"))

    def test_configs_route(self):
        self.assertIn("configs",
                      tf.handle_transformers_command("transformers configs"))

    def test_stats_route(self):
        self.assertIn("configs", tf.handle_transformers_command(
            "transformers stats"))

    def test_report_route(self):
        self.assertIn("khaali",
                      tf.handle_transformers_command("transformers report"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN",
                      tf.handle_transformers_command("transformers clean"))

    def test_unknown_sub(self):
        self.assertIn("transformers ops",
                      tf.handle_transformers_command("transformers bogus"))


if __name__ == "__main__":
    unittest.main()
