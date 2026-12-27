"""PEFT layer tests (repo #20, Apache-2.0 port).
Offline + deterministic: state/audit tmp mein, zero network.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import peft_layer as peft


class PeftCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_PEFT_STATE",
            "OKTIMAS_PEFT_AUDIT_LOG")}
        os.environ["OKTIMAS_PEFT_STATE"] = str(base / "peft_state.json")
        os.environ["OKTIMAS_PEFT_AUDIT_LOG"] = str(base / "peft_audit.jsonl")

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class AdapterConfigTests(PeftCase):
    def test_adapter_config_roundtrip(self):
        cfg = peft.AdapterConfig("test-lora", "lora", ["q_proj", "v_proj"],
                                 rank=8, alpha=16.0, dropout=0.1,
                                 prefix_length=5)
        d = cfg.to_dict()
        self.assertEqual(d["name"], "test-lora")
        self.assertEqual(d["adapter_type"], "lora")
        self.assertEqual(d["target_modules"], ["q_proj", "v_proj"])
        self.assertEqual(d["rank"], 8)
        self.assertEqual(d["alpha"], 16.0)
        cfg2 = peft.AdapterConfig.from_dict(d)
        self.assertEqual(cfg2.name, "test-lora")
        self.assertEqual(cfg2.rank, 8)
        self.assertEqual(cfg2.alpha, 16.0)

    def test_adapters_available(self):
        self.assertIn("lora", peft.AVAILABLE_ADAPTERS)
        self.assertIn("ia3", peft.AVAILABLE_ADAPTERS)
        self.assertIn("prefix", peft.AVAILABLE_ADAPTERS)
        self.assertIn("qlora", peft.AVAILABLE_ADAPTERS)

    def test_adapter_exists(self):
        self.assertTrue(peft.adapter_exists("lora"))
        self.assertTrue(peft.adapter_exists("ia3"))
        self.assertTrue(peft.adapter_exists("prefix"))
        self.assertTrue(peft.adapter_exists("qlora"))
        self.assertFalse(peft.adapter_exists("ghost"))


class AdapterTests(PeftCase):
    def test_lora_adapter(self):
        cfg = peft.AdapterConfig("test-lora", "lora", ["q_proj"], rank=4,
                                 alpha=8.0)
        adapter = peft.create_adapter(cfg)
        X = [[0.1, 0.2, 0.3, 0.4], [0.5, 0.6, 0.7, 0.8]]
        out = adapter.forward(X, "q_proj")
        self.assertEqual(len(out), 2)
        self.assertEqual(len(out[0]), 4)

    def test_ia3_adapter(self):
        cfg = peft.AdapterConfig("test-ia3", "ia3", ["q_proj"], rank=4,
                                 seed=42)
        adapter = peft.create_adapter(cfg)
        X = [[0.1, 0.2, 0.3, 0.4], [0.5, 0.6, 0.7, 0.8]]
        out = adapter.forward(X, "q_proj")
        self.assertEqual(len(out), 2)
        self.assertEqual(len(out[0]), 4)

    def test_prefix_adapter(self):
        cfg = peft.AdapterConfig("test-prefix", "prefix", ["q_proj"],
                                 rank=4, prefix_length=2)
        adapter = peft.create_adapter(cfg)
        X = [[0.1, 0.2, 0.3, 0.4], [0.5, 0.6, 0.7, 0.8]]
        out = adapter.forward(X, "q_proj")
        self.assertEqual(len(out), 2)
        self.assertEqual(len(out[0]), 4)

    def test_qlora_adapter(self):
        cfg = peft.AdapterConfig("test-qlora", "qlora", ["q_proj"],
                                 rank=8, quantize_4bit=True)
        adapter = peft.create_adapter(cfg)
        X = [[0.1, 0.2, 0.3, 0.4], [0.5, 0.6, 0.7, 0.8]]
        out = adapter.forward(X, "q_proj")
        self.assertEqual(len(out), 2)
        self.assertEqual(len(out[0]), 4)

    def test_trainable_params(self):
        cfg = peft.AdapterConfig("test-lora", "lora", ["q_proj", "v_proj"],
                                 rank=8, alpha=16.0)
        adapter = peft.create_adapter(cfg)
        params = adapter.trainable_params()
        # 2 targets * 2 matrices * 8 * 8 = 256
        self.assertEqual(params, 2 * 8 * 8 * 2)

    def test_create_adapter_bad_type(self):
        cfg = peft.AdapterConfig("test-bad", "ghost", ["q_proj"], rank=8)
        with self.assertRaises(peft.PEFTError) as ctx:
            peft.create_adapter(cfg)
        self.assertEqual(ctx.exception.code, "bad_adapter_type")


class ToolTests(PeftCase):
    def test_check_op(self):
        self.assertIn("PEFT LAYER", peft.tool_peft(op="check"))

    def test_version_op(self):
        self.assertIn("v1.0.0", peft.tool_peft(op="version"))

    def test_adapters_op(self):
        out = peft.tool_peft(op="adapters")
        self.assertIn("lora", out)
        self.assertIn("ia3", out)
        self.assertIn("prefix", out)

    def test_config_add_op(self):
        out = peft.tool_peft(op="adapter_add", adapter_name="test-lora",
                             adapter_type="lora",
                             target_modules="q_proj,v_proj",
                             rank=8, alpha=16.0, dropout=0.1,
                             prefix_length=5)
        self.assertIn("✅", out)
        self.assertIn("test-lora", out)

    def test_config_add_bad_type(self):
        out = peft.tool_peft(op="adapter_add", adapter_name="test-bad",
                             adapter_type="ghost",
                             target_modules="q_proj", rank=8)
        self.assertIn("❌", out)

    def test_config_show_op(self):
        peft.tool_peft(op="adapter_add", adapter_name="show-lora",
                       adapter_type="lora",
                       target_modules="q_proj", rank=8)
        out = peft.tool_peft(op="adapter_show", adapter_name="show-lora")
        self.assertIn("show-lora", out)
        self.assertIn("lora", out)

    def test_config_remove_op(self):
        peft.tool_peft(op="adapter_add", adapter_name="tmp-lora",
                       adapter_type="lora", target_modules="q_proj", rank=8)
        out = peft.tool_peft(op="adapter_remove", adapter_name="tmp-lora")
        self.assertIn("removed", out)

    def test_forward_op(self):
        peft.tool_peft(op="adapter_add", adapter_name="fwd-lora",
                       adapter_type="lora",
                       target_modules="q_proj", rank=8)
        out = peft.tool_peft(op="forward", adapter_id="adapter_1",
                             X_json="[[1,2,3],[4,5,6]]",
                             target="q_proj")
        self.assertIn("forward", out.lower())

    def test_score_op(self):
        peft.tool_peft(op="adapter_add", adapter_name="score-lora",
                       adapter_type="lora",
                       target_modules="q_proj", rank=8)
        out = peft.tool_peft(op="score", adapter_id="adapter_1",
                             X_json="[[1,2,3],[4,5,6]]",
                             y_json="[0,1]", metric="accuracy")
        self.assertIn("score", out.lower())

    def test_clean_dry(self):
        out = peft.tool_peft(op="clean")
        self.assertIn("DRY-RUN", out)

    def test_never_raises(self):
        for kw in ({"op": "forward", "adapter_id": "ghost", "X_json": "[[1]]"},
                   {"op": "score", "adapter_id": "ghost",
                    "X_json": "[[1]]", "y_json": "[0]"}):
            out = peft.tool_peft(**kw)
            self.assertIn("❌", out)


class DispatcherTests(PeftCase):
    def test_non_prefix(self):
        self.assertIsNone(peft.handle_peft_command("langfuse check"))
        self.assertIsNone(peft.handle_peft_command("sklearn check"))

    def test_peft_route(self):
        self.assertIn("PEFT LAYER", peft.handle_peft_command("peft"))

    def test_adapters_route(self):
        self.assertIn("ADAPTERS",
                      peft.handle_peft_command("peft adapters"))

    def test_config_add_route(self):
        self.assertIn("✅", peft.handle_peft_command(
            "peft adapter add test-route lora q_proj,v_proj 8"))

    def test_forward_route(self):
        peft.handle_peft_command("peft adapter add fwd-route lora q_proj 8")
        self.assertIn("forward", peft.handle_peft_command(
            "peft forward adapter_1 [[1,2,3]] q_proj").lower())

    def test_score_route(self):
        peft.handle_peft_command("peft adapter add score-route lora q_proj 8")
        self.assertIn("score", peft.handle_peft_command(
            "peft score adapter_1 [[1,2,3]] [0,1]").lower())

    def test_stats_route(self):
        self.assertIn("adapters", peft.handle_peft_command("peft stats"))

    def test_report_route(self):
        self.assertIn("adapters", peft.handle_peft_command("peft report"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN", peft.handle_peft_command("peft clean"))

    def test_unknown_sub(self):
        self.assertIn("peft ops", peft.handle_peft_command("peft bogus"))


if __name__ == "__main__":
    unittest.main()
