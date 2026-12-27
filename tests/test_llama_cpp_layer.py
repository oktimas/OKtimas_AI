"""llama.cpp layer tests (repo #24 / #39-nayi, Wave 36, MIT port).
Offline + deterministic: state/audit tmp mein, zero network.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import llama_cpp_layer as llama_cpp


class LlamaCppCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_LLAMA_CPP_STATE",
            "OKTIMAS_LLAMA_CPP_AUDIT_LOG")}
        os.environ["OKTIMAS_LLAMA_CPP_STATE"] = str(base / "llama_cpp_state.json")
        os.environ["OKTIMAS_LLAMA_CPP_AUDIT_LOG"] = str(base / "llama_cpp_audit.jsonl")

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class ModelConfigTests(LlamaCppCase):
    def test_model_config_roundtrip(self):
        cfg = llama_cpp.ModelConfig("test-model", "/models/llama3.gguf", "q4_k",
                                     "cpu", 4096, 512, 128, 0.7, 0.9, 40, 1.1, 42)
        d = cfg.to_dict()
        self.assertEqual(d["name"], "test-model")
        self.assertEqual(d["model_path"], "/models/llama3.gguf")
        self.assertEqual(d["quantize"], "q4_k")
        self.assertEqual(d["backend"], "cpu")
        self.assertEqual(d["ctx"], 4096)
        cfg2 = llama_cpp.ModelConfig.from_dict(d)
        self.assertEqual(cfg2.name, "test-model")
        self.assertEqual(ctx := cfg2.ctx, 4096)

    def test_quantize_schemas(self):
        self.assertIn("q4_k", llama_cpp.QUANTIZE_SCHEMAS)
        self.assertIn("q8_0", llama_cpp.QUANTIZE_SCHEMAS)
        self.assertIn("q5_k", llama_cpp.QUANTIZE_SCHEMAS)
        self.assertIn("q6_k", llama_cpp.QUANTIZE_SCHEMAS)
        self.assertIn("f16", llama_cpp.QUANTIZE_SCHEMAS)
        self.assertIn("q3_k", llama_cpp.QUANTIZE_SCHEMAS)

    def test_backends(self):
        self.assertIn("cpu", llama_cpp.BACKENDS)
        self.assertIn("cuda", llama_cpp.BACKENDS)
        self.assertIn("metal", llama_cpp.BACKENDS)
        self.assertIn("vulkan", llama_cpp.BACKENDS)
        self.assertIn("sycl", llama_cpp.BACKENDS)


class ModelTests(LlamaCppCase):
    def test_add_model(self):
        out = llama_cpp.tool_llama_cpp(op="model_add", name="test-model",
                                        model_path="/models/llama3.gguf",
                                        quantize="q4_k", backend="cpu", ctx=4096)
        self.assertIn("test-model", out)
        self.assertIn("q4_k", out)
        self.assertIn("cpu", out)

    def test_add_model_bad_quantize(self):
        out = llama_cpp.tool_llama_cpp(op="model_add", name="bad-model",
                                        model_path="/models/llama3.gguf",
                                        quantize="bad_quant")
        self.assertIn("❌", out)

    def test_add_model_bad_backend(self):
        out = llama_cpp.tool_llama_cpp(op="model_add", name="bad-model",
                                        model_path="/models/llama3.gguf",
                                        quantize="q4_k", backend="bad_backend")
        self.assertIn("❌", out)

    def test_add_model_empty_name(self):
        out = llama_cpp.tool_llama_cpp(op="model_add", name="",
                                        model_path="/models/llama3.gguf",
                                        quantize="q4_k")
        self.assertIn("❌", out)

    def test_add_model_empty_path(self):
        out = llama_cpp.tool_llama_cpp(op="model_add", name="test-model",
                                        model_path="", quantize="q4_k")
        self.assertIn("❌", out)

    def test_list_models(self):
        llama_cpp.tool_llama_cpp(op="model_add", name="list-test",
                                  model_path="/models/llama3.gguf",
                                  quantize="q4_k")
        out = llama_cpp.tool_llama_cpp(op="models")
        self.assertIn("list-test", out)

    def test_show_model(self):
        llama_cpp.tool_llama_cpp(op="model_add", name="show-test",
                                  model_path="/models/mistral.gguf",
                                  quantize="q8_0", backend="cuda", ctx=8192)
        out = llama_cpp.tool_llama_cpp(op="model_show", name="show-test")
        self.assertIn("show-test", out)
        self.assertIn("q8_0", out)
        self.assertIn("cuda", out)

    def test_show_missing_model(self):
        out = llama_cpp.tool_llama_cpp(op="model_show", name="ghost-model")
        self.assertIn("❌", out)

    def test_remove_model(self):
        llama_cpp.tool_llama_cpp(op="model_add", name="remove-test",
                                  model_path="/models/llama3.gguf",
                                  quantize="q4_k")
        out = llama_cpp.tool_llama_cpp(op="model_remove", name="remove-test")
        self.assertIn("removed", out)

    def test_remove_missing_model(self):
        out = llama_cpp.tool_llama_cpp(op="model_remove", name="ghost-model")
        self.assertIn("❌", out)


class ChatCompleteTests(LlamaCppCase):
    def test_chat(self):
        llama_cpp.tool_llama_cpp(op="model_add", name="chat-test",
                                  model_path="/models/llama3.gguf",
                                  quantize="q4_k")
        out = llama_cpp.tool_llama_cpp(op="chat", model_id="model_1",
                                        message="hello", system="you are helpful")
        self.assertIn("chat", out.lower())
        self.assertIn("hello", out.lower())

    def test_chat_missing_model(self):
        out = llama_cpp.tool_llama_cpp(op="chat", model_id="ghost", message="hi")
        self.assertIn("❌", out)

    def test_chat_empty_message(self):
        llama_cpp.tool_llama_cpp(op="model_add", name="chat-empty",
                                  model_path="/models/llama3.gguf",
                                  quantize="q4_k")
        out = llama_cpp.tool_llama_cpp(op="chat", model_id="model_1", message="")
        self.assertIn("❌", out)

    def test_complete(self):
        llama_cpp.tool_llama_cpp(op="model_add", name="complete-test",
                                  model_path="/models/codellama.gguf",
                                  quantize="f16")
        out = llama_cpp.tool_llama_cpp(op="complete", model_id="model_1",
                                        prompt="def hello():")
        self.assertIn("complete", out.lower())
        self.assertIn("def hello", out.lower())

    def test_complete_missing_model(self):
        out = llama_cpp.tool_llama_cpp(op="complete", model_id="ghost", prompt="hi")
        self.assertIn("❌", out)


class ServeTests(LlamaCppCase):
    def test_serve(self):
        llama_cpp.tool_llama_cpp(op="model_add", name="serve-test",
                                  model_path="/models/llama3.gguf",
                                  quantize="q4_k")
        out = llama_cpp.tool_llama_cpp(op="serve", port=8080)
        self.assertIn("port", out.lower())
        self.assertIn("8080", out)


class StatsReportTests(LlamaCppCase):
    def test_stats(self):
        llama_cpp.tool_llama_cpp(op="model_add", name="stats-test",
                                  model_path="/models/llama3.gguf",
                                  quantize="q4_k")
        out = llama_cpp.tool_llama_cpp(op="stats")
        self.assertIn("models", out.lower())

    def test_report(self):
        llama_cpp.tool_llama_cpp(op="model_add", name="report-test",
                                  model_path="/models/llama3.gguf",
                                  quantize="q4_k")
        out = llama_cpp.tool_llama_cpp(op="report")
        self.assertIn("models", out.lower())

    def test_clean_dry(self):
        out = llama_cpp.tool_llama_cpp(op="clean")
        self.assertIn("DRY-RUN", out)

    def test_clean_confirm(self):
        llama_cpp.tool_llama_cpp(op="model_add", name="clean-test",
                                  model_path="/models/llama3.gguf",
                                  quantize="q4_k")
        out = llama_cpp.tool_llama_cpp(op="clean", confirm="yes")
        self.assertIn("models_dropped", out)


class DispatcherTests(LlamaCppCase):
    def test_non_prefix(self):
        self.assertIsNone(llama_cpp.handle_llama_cpp_command("vllm check"))
        self.assertIsNone(llama_cpp.handle_llama_cpp_command("ollama check"))

    def test_llama_cpp_route(self):
        self.assertIn("LLAMA.CPP LAYER", llama_cpp.handle_llama_cpp_command("llama_cpp"))

    def test_llama_route(self):
        self.assertIn("LLAMA.CPP LAYER", llama_cpp.handle_llama_cpp_command("llama"))

    def test_models_route(self):
        self.assertIn("MODELS", llama_cpp.handle_llama_cpp_command("llama_cpp models"))

    def test_model_add_route(self):
        self.assertIn("add kiya", llama_cpp.handle_llama_cpp_command(
            "llama_cpp model add route-test /models/llama3.gguf q4_k cpu 4096").lower())

    def test_chat_route(self):
        llama_cpp.handle_llama_cpp_command("llama_cpp model add chat-route /models/llama3.gguf q4_k cpu 4096")
        self.assertIn("chat", llama_cpp.handle_llama_cpp_command(
            "llama_cpp chat model_1 hello").lower())

    def test_complete_route(self):
        llama_cpp.handle_llama_cpp_command("llama_cpp model add complete-route /models/codellama.gguf f16 cpu 4096")
        self.assertIn("complete", llama_cpp.handle_llama_cpp_command(
            "llama_cpp complete model_1 def hello").lower())

    def test_serve_route(self):
        self.assertIn("port", llama_cpp.handle_llama_cpp_command(
            "llama_cpp serve 8080").lower())

    def test_stats_route(self):
        self.assertIn("models", llama_cpp.handle_llama_cpp_command("llama_cpp stats"))

    def test_report_route(self):
        self.assertIn("models", llama_cpp.handle_llama_cpp_command("llama_cpp report"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN", llama_cpp.handle_llama_cpp_command("llama_cpp clean"))

    def test_unknown_sub(self):
        self.assertIn("llama_cpp ops", llama_cpp.handle_llama_cpp_command("llama_cpp bogus"))


class NeverRaisesTests(LlamaCppCase):
    def test_never_raises(self):
        for kw in ({"op": "chat", "model_id": "ghost", "message": "hi"},
                   {"op": "complete", "model_id": "ghost", "prompt": "hi"},
                   {"op": "model_show", "name": "ghost"}):
            out = llama_cpp.tool_llama_cpp(**kw)
            self.assertIn("❌", out)


if __name__ == "__main__":
    unittest.main()
