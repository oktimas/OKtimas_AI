"""vLLM layer tests (repo #23 / #38-nayi, Wave 35, Apache-2.0 port).
Offline + deterministic: state/audit tmp mein, zero network.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import vllm_layer as vllm


class VLLMCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_VLLM_STATE",
            "OKTIMAS_VLLM_AUDIT_LOG")}
        os.environ["OKTIMAS_VLLM_STATE"] = str(base / "vllm_state.json")
        os.environ["OKTIMAS_VLLM_AUDIT_LOG"] = str(base / "vllm_audit.jsonl")

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class ModelConfigTests(VLLMCase):
    def test_model_config_roundtrip(self):
        cfg = vllm.ModelConfig("test-model", "llama3", "awq",
                                tp=2, pp=1, block_size=16, max_batch=256,
                                max_model_len=4096, gpu_memory_util=0.9, seed=42)
        d = cfg.to_dict()
        self.assertEqual(d["name"], "test-model")
        self.assertEqual(d["base_model"], "llama3")
        self.assertEqual(d["quantize"], "awq")
        self.assertEqual(d["tp"], 2)
        self.assertEqual(d["pp"], 1)
        cfg2 = vllm.ModelConfig.from_dict(d)
        self.assertEqual(cfg2.name, "test-model")
        self.assertEqual(cfg2.base_model, "llama3")
        self.assertEqual(cfg2.quantize, "awq")

    def test_quantize_schemas(self):
        self.assertIn("awq", vllm.QUANTIZE_SCHEMAS)
        self.assertIn("gptq", vllm.QUANTIZE_SCHEMAS)
        self.assertIn("fp8", vllm.QUANTIZE_SCHEMAS)
        self.assertIn("int8", vllm.QUANTIZE_SCHEMAS)
        self.assertIn("none", vllm.QUANTIZE_SCHEMAS)


class ModelTests(VLLMCase):
    def test_add_model(self):
        out = vllm.tool_vllm(op="model_add", name="test-model",
                              base_model="llama3", quantize="awq")
        self.assertIn("test-model", out)
        self.assertIn("llama3", out)
        self.assertIn("awq", out)

    def test_add_model_bad_quantize(self):
        out = vllm.tool_vllm(op="model_add", name="bad-model",
                              base_model="llama3", quantize="bad_quant")
        self.assertIn("❌", out)

    def test_add_model_empty_name(self):
        out = vllm.tool_vllm(op="model_add", name="",
                              base_model="llama3", quantize="awq")
        self.assertIn("❌", out)

    def test_add_model_tp_pp(self):
        out = vllm.tool_vllm(op="model_add", name="tp-model",
                              base_model="llama3", quantize="none",
                              tp=4, pp=2, block_size=32, max_batch=512)
        self.assertIn("tp-model", out)
        self.assertIn("tp=4", out)

    def test_list_models(self):
        vllm.tool_vllm(op="model_add", name="list-test",
                        base_model="llama3", quantize="awq")
        out = vllm.tool_vllm(op="models")
        self.assertIn("list-test", out)

    def test_show_model(self):
        vllm.tool_vllm(op="model_add", name="show-test",
                        base_model="mistral", quantize="gptq", tp=2)
        out = vllm.tool_vllm(op="model_show", name="show-test")
        self.assertIn("show-test", out)
        self.assertIn("mistral", out)
        self.assertIn("gptq", out)

    def test_show_missing_model(self):
        out = vllm.tool_vllm(op="model_show", name="ghost-model")
        self.assertIn("❌", out)

    def test_remove_model(self):
        vllm.tool_vllm(op="model_add", name="remove-test",
                        base_model="llama3", quantize="awq")
        out = vllm.tool_vllm(op="model_remove", name="remove-test")
        self.assertIn("removed", out)

    def test_remove_missing_model(self):
        out = vllm.tool_vllm(op="model_remove", name="ghost-model")
        self.assertIn("❌", out)


class ChatCompleteTests(VLLMCase):
    def test_chat(self):
        vllm.tool_vllm(op="model_add", name="chat-test",
                        base_model="llama3", quantize="awq")
        out = vllm.tool_vllm(op="chat", model_id="model_1",
                              message="hello", system="you are helpful")
        self.assertIn("chat", out.lower())
        self.assertIn("hello", out.lower())

    def test_chat_missing_model(self):
        out = vllm.tool_vllm(op="chat", model_id="ghost", message="hi")
        self.assertIn("❌", out)

    def test_chat_empty_message(self):
        vllm.tool_vllm(op="model_add", name="chat-empty",
                        base_model="llama3", quantize="awq")
        out = vllm.tool_vllm(op="chat", model_id="model_1", message="")
        self.assertIn("❌", out)

    def test_complete(self):
        vllm.tool_vllm(op="model_add", name="complete-test",
                        base_model="codellama", quantize="fp8")
        out = vllm.tool_vllm(op="complete", model_id="model_1",
                              prompt="def hello():")
        self.assertIn("complete", out.lower())
        self.assertIn("def hello", out.lower())

    def test_complete_missing_model(self):
        out = vllm.tool_vllm(op="complete", model_id="ghost", prompt="hi")
        self.assertIn("❌", out)


class ServeTests(VLLMCase):
    def test_serve(self):
        vllm.tool_vllm(op="model_add", name="serve-test",
                        base_model="llama3", quantize="awq")
        out = vllm.tool_vllm(op="serve", port=8000)
        self.assertIn("port", out.lower())
        self.assertIn("8000", out)


class StatsReportTests(VLLMCase):
    def test_stats(self):
        vllm.tool_vllm(op="model_add", name="stats-test",
                        base_model="llama3", quantize="awq")
        out = vllm.tool_vllm(op="stats")
        self.assertIn("models", out.lower())

    def test_report(self):
        vllm.tool_vllm(op="model_add", name="report-test",
                        base_model="llama3", quantize="awq")
        out = vllm.tool_vllm(op="report")
        self.assertIn("models", out.lower())

    def test_clean_dry(self):
        out = vllm.tool_vllm(op="clean")
        self.assertIn("DRY-RUN", out)

    def test_clean_confirm(self):
        vllm.tool_vllm(op="model_add", name="clean-test",
                        base_model="llama3", quantize="awq")
        out = vllm.tool_vllm(op="clean", confirm="yes")
        self.assertIn("models_dropped", out)


class DispatcherTests(VLLMCase):
    def test_non_prefix(self):
        self.assertIsNone(vllm.handle_vllm_command("ollama check"))
        self.assertIsNone(vllm.handle_vllm_command("unsloth check"))

    def test_vllm_route(self):
        self.assertIn("VLLM LAYER", vllm.handle_vllm_command("vllm"))

    def test_models_route(self):
        self.assertIn("MODELS", vllm.handle_vllm_command("vllm models"))

    def test_model_add_route(self):
        self.assertIn("add kiya", vllm.handle_vllm_command(
            "vllm model add route-test llama3 awq").lower())

    def test_chat_route(self):
        vllm.handle_vllm_command("vllm model add chat-route llama3 awq")
        self.assertIn("chat", vllm.handle_vllm_command(
            "vllm chat model_1 hello").lower())

    def test_complete_route(self):
        vllm.handle_vllm_command("vllm model add complete-route codellama fp8")
        self.assertIn("complete", vllm.handle_vllm_command(
            "vllm complete model_1 def hello").lower())

    def test_serve_route(self):
        self.assertIn("port", vllm.handle_vllm_command(
            "vllm serve 8000").lower())

    def test_stats_route(self):
        self.assertIn("models", vllm.handle_vllm_command("vllm stats"))

    def test_report_route(self):
        self.assertIn("models", vllm.handle_vllm_command("vllm report"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN", vllm.handle_vllm_command("vllm clean"))

    def test_unknown_sub(self):
        self.assertIn("vllm ops", vllm.handle_vllm_command("vllm bogus"))


class NeverRaisesTests(VLLMCase):
    def test_never_raises(self):
        for kw in ({"op": "chat", "model_id": "ghost", "message": "hi"},
                   {"op": "complete", "model_id": "ghost", "prompt": "hi"},
                   {"op": "model_show", "name": "ghost"}):
            out = vllm.tool_vllm(**kw)
            self.assertIn("❌", out)


if __name__ == "__main__":
    unittest.main()
