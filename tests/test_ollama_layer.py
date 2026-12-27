"""Ollama layer tests (repo #22 / #37-nayi, Wave 34, MIT port).
Offline + deterministic: state/audit tmp mein, zero network.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import ollama_layer as ollama


class OllamaCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_OLLAMA_STATE",
            "OKTIMAS_OLLAMA_AUDIT_LOG")}
        os.environ["OKTIMAS_OLLAMA_STATE"] = str(base / "ollama_state.json")
        os.environ["OKTIMAS_OLLAMA_AUDIT_LOG"] = str(base / "ollama_audit.jsonl")

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class ModelConfigTests(OllamaCase):
    def test_model_config_roundtrip(self):
        cfg = ollama.ModelConfig("test-model", "llama3", "q4_k",
                                  "template", "system", 0.7, 0.9, 40, 2048, 42)
        d = cfg.to_dict()
        self.assertEqual(d["name"], "test-model")
        self.assertEqual(d["base_model"], "llama3")
        self.assertEqual(d["quantize"], "q4_k")
        self.assertEqual(d["temperature"], 0.7)
        cfg2 = ollama.ModelConfig.from_dict(d)
        self.assertEqual(cfg2.name, "test-model")
        self.assertEqual(cfg2.base_model, "llama3")
        self.assertEqual(cfg2.quantize, "q4_k")

    def test_quantize_schemas(self):
        self.assertIn("q4_k", ollama.QUANTIZE_SCHEMAS)
        self.assertIn("q8_0", ollama.QUANTIZE_SCHEMAS)
        self.assertIn("f16", ollama.QUANTIZE_SCHEMAS)
        self.assertIn("q5_k", ollama.QUANTIZE_SCHEMAS)
        self.assertIn("q6_k", ollama.QUANTIZE_SCHEMAS)


class ModelTests(OllamaCase):
    def test_add_model(self):
        out = ollama.tool_ollama(op="model_add", name="test-model",
                                  base_model="llama3", quantize="q4_k")
        self.assertIn("✅" if "✅" in out else "add kiya", out.lower()
                      if "add kiya" in out.lower() else out)
        self.assertIn("test-model", out)
        self.assertIn("llama3", out)

    def test_add_model_bad_quantize(self):
        out = ollama.tool_ollama(op="model_add", name="bad-model",
                                  base_model="llama3", quantize="bad_quant")
        self.assertIn("❌", out)

    def test_add_model_empty_name(self):
        out = ollama.tool_ollama(op="model_add", name="",
                                  base_model="llama3", quantize="q4_k")
        self.assertIn("❌", out)

    def test_list_models(self):
        ollama.tool_ollama(op="model_add", name="list-test",
                            base_model="llama3", quantize="q4_k")
        out = ollama.tool_ollama(op="models")
        self.assertIn("list-test", out)

    def test_show_model(self):
        ollama.tool_ollama(op="model_add", name="show-test",
                            base_model="mistral", quantize="q8_0")
        out = ollama.tool_ollama(op="model_show", name="show-test")
        self.assertIn("show-test", out)
        self.assertIn("mistral", out)
        self.assertIn("q8_0", out)

    def test_show_missing_model(self):
        out = ollama.tool_ollama(op="model_show", name="ghost-model")
        self.assertIn("❌", out)

    def test_remove_model(self):
        ollama.tool_ollama(op="model_add", name="remove-test",
                            base_model="llama3", quantize="q4_k")
        out = ollama.tool_ollama(op="model_remove", name="remove-test")
        self.assertIn("removed", out)

    def test_remove_missing_model(self):
        out = ollama.tool_ollama(op="model_remove", name="ghost-model")
        self.assertIn("❌", out)


class ChatCompleteTests(OllamaCase):
    def test_chat(self):
        ollama.tool_ollama(op="model_add", name="chat-test",
                            base_model="llama3", quantize="q4_k")
        out = ollama.tool_ollama(op="chat", model_id="model_1",
                                  message="hello", system="you are helpful")
        self.assertIn("chat", out.lower())
        self.assertIn("hello", out.lower())

    def test_chat_missing_model(self):
        out = ollama.tool_ollama(op="chat", model_id="ghost", message="hi")
        self.assertIn("❌", out)

    def test_chat_empty_message(self):
        ollama.tool_ollama(op="model_add", name="chat-empty",
                            base_model="llama3", quantize="q4_k")
        out = ollama.tool_ollama(op="chat", model_id="model_1", message="")
        self.assertIn("❌", out)

    def test_complete(self):
        ollama.tool_ollama(op="model_add", name="complete-test",
                            base_model="codellama", quantize="f16")
        out = ollama.tool_ollama(op="complete", model_id="model_1",
                                  prompt="def hello():")
        self.assertIn("complete", out.lower())
        self.assertIn("def hello", out.lower())

    def test_complete_missing_model(self):
        out = ollama.tool_ollama(op="complete", model_id="ghost", prompt="hi")
        self.assertIn("❌", out)


class ServeTests(OllamaCase):
    def test_serve(self):
        ollama.tool_ollama(op="model_add", name="serve-test",
                            base_model="llama3", quantize="q4_k")
        out = ollama.tool_ollama(op="serve", port=11434)
        self.assertIn("port", out.lower())
        self.assertIn("11434", out)


class StatsReportTests(OllamaCase):
    def test_stats(self):
        ollama.tool_ollama(op="model_add", name="stats-test",
                            base_model="llama3", quantize="q4_k")
        out = ollama.tool_ollama(op="stats")
        self.assertIn("models", out.lower())

    def test_report(self):
        ollama.tool_ollama(op="model_add", name="report-test",
                            base_model="llama3", quantize="q4_k")
        out = ollama.tool_ollama(op="report")
        self.assertIn("models", out.lower())

    def test_clean_dry(self):
        out = ollama.tool_ollama(op="clean")
        self.assertIn("DRY-RUN", out)

    def test_clean_confirm(self):
        ollama.tool_ollama(op="model_add", name="clean-test",
                            base_model="llama3", quantize="q4_k")
        out = ollama.tool_ollama(op="clean", confirm="yes")
        self.assertIn("models_dropped", out)


class DispatcherTests(OllamaCase):
    def test_non_prefix(self):
        self.assertIsNone(ollama.handle_ollama_command("unsloth check"))
        self.assertIsNone(ollama.handle_ollama_command("peft check"))

    def test_ollama_route(self):
        self.assertIn("OLLAMA LAYER", ollama.handle_ollama_command("ollama"))

    def test_models_route(self):
        self.assertIn("MODELS", ollama.handle_ollama_command("ollama models"))

    def test_model_add_route(self):
        self.assertIn("add kiya", ollama.handle_ollama_command(
            "ollama model add route-test llama3 q4_k").lower())

    def test_chat_route(self):
        ollama.handle_ollama_command("ollama model add chat-route llama3 q4_k")
        self.assertIn("chat", ollama.handle_ollama_command(
            "ollama chat model_1 hello").lower())

    def test_complete_route(self):
        ollama.handle_ollama_command("ollama model add complete-route codellama f16")
        self.assertIn("complete", ollama.handle_ollama_command(
            "ollama complete model_1 def hello").lower())

    def test_serve_route(self):
        self.assertIn("port", ollama.handle_ollama_command(
            "ollama serve 11434").lower())

    def test_stats_route(self):
        self.assertIn("models", ollama.handle_ollama_command("ollama stats"))

    def test_report_route(self):
        self.assertIn("models", ollama.handle_ollama_command("ollama report"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN", ollama.handle_ollama_command("ollama clean"))

    def test_unknown_sub(self):
        self.assertIn("ollama ops", ollama.handle_ollama_command("ollama bogus"))


class NeverRaisesTests(OllamaCase):
    def test_never_raises(self):
        for kw in ({"op": "chat", "model_id": "ghost", "message": "hi"},
                   {"op": "complete", "model_id": "ghost", "prompt": "hi"},
                   {"op": "model_show", "name": "ghost"}):
            out = ollama.tool_ollama(**kw)
            self.assertIn("❌", out)


if __name__ == "__main__":
    unittest.main()
