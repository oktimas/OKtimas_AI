"""Unsloth layer tests (repo #21 / #36-nayi, Wave 33, Apache-2.0 port).
Offline + deterministic: state/audit tmp mein, zero network.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import unsloth_layer as unsloth


class UnslothCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        base = Path(self.tmp.name)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_UNSLOTH_STATE",
            "OKTIMAS_UNSLOTH_AUDIT_LOG")}
        os.environ["OKTIMAS_UNSLOTH_STATE"] = str(base / "unsloth_state.json")
        os.environ["OKTIMAS_UNSLOTH_AUDIT_LOG"] = str(base / "unsloth_audit.jsonl")

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class AdapterConfigTests(UnslothCase):
    def test_adapter_config_roundtrip(self):
        cfg = unsloth.AdapterConfig("test-lora", "lora", ["q_proj", "v_proj"],
                                     rank=8, alpha=16.0, dropout=0.1,
                                     prefix_length=5)
        d = cfg.to_dict()
        self.assertEqual(d["name"], "test-lora")
        self.assertEqual(d["adapter_type"], "lora")
        self.assertEqual(d["target_modules"], ["q_proj", "v_proj"])
        self.assertEqual(d["rank"], 8)
        self.assertEqual(d["alpha"], 16.0)
        cfg2 = unsloth.AdapterConfig.from_dict(d)
        self.assertEqual(cfg2.name, "test-lora")
        self.assertEqual(cfg2.rank, 8)
        self.assertEqual(cfg2.alpha, 16.0)

    def test_adapters_available(self):
        self.assertIn("lora", unsloth.AVAILABLE_ADAPTERS)
        self.assertIn("ia3", unsloth.AVAILABLE_ADAPTERS)
        self.assertIn("prefix", unsloth.AVAILABLE_ADAPTERS)
        self.assertIn("qlora", unsloth.AVAILABLE_ADAPTERS)

    def test_adapter_exists(self):
        self.assertTrue(unsloth.adapter_exists("lora"))
        self.assertTrue(unsloth.adapter_exists("ia3"))
        self.assertTrue(unsloth.adapter_exists("prefix"))
        self.assertTrue(unsloth.adapter_exists("qlora"))
        self.assertFalse(unsloth.adapter_exists("ghost"))


class AdapterTests(UnslothCase):
    def test_lora_adapter(self):
        cfg = unsloth.AdapterConfig("test-lora", "lora", ["q_proj"], rank=4,
                                     alpha=8.0)
        adapter = unsloth.create_adapter(cfg)
        X = [[0.1, 0.2, 0.3, 0.4], [0.5, 0.6, 0.7, 0.8]]
        out = adapter.forward(X, "q_proj")
        self.assertEqual(len(out), 2)
        self.assertEqual(len(out[0]), 4)

    def test_ia3_adapter(self):
        cfg = unsloth.AdapterConfig("test-ia3", "ia3", ["q_proj"], rank=4,
                                     seed=42)
        adapter = unsloth.create_adapter(cfg)
        X = [[0.1, 0.2, 0.3, 0.4], [0.5, 0.6, 0.7, 0.8]]
        out = adapter.forward(X, "q_proj")
        self.assertEqual(len(out), 2)
        self.assertEqual(len(out[0]), 4)

    def test_prefix_adapter(self):
        cfg = unsloth.AdapterConfig("test-prefix", "prefix", ["q_proj"],
                                     rank=4, prefix_length=2)
        adapter = unsloth.create_adapter(cfg)
        X = [[0.1, 0.2, 0.3, 0.4], [0.5, 0.6, 0.7, 0.8]]
        out = adapter.forward(X, "q_proj")
        self.assertEqual(len(out), 2)
        self.assertEqual(len(out[0]), 4)

    def test_qlora_adapter(self):
        cfg = unsloth.AdapterConfig("test-qlora", "qlora", ["q_proj"],
                                     rank=8, quantize_4bit=True)
        adapter = unsloth.create_adapter(cfg)
        X = [[0.1, 0.2, 0.3, 0.4], [0.5, 0.6, 0.7, 0.8]]
        out = adapter.forward(X, "q_proj")
        self.assertEqual(len(out), 2)
        self.assertEqual(len(out[0]), 4)

    def test_trainable_params(self):
        cfg = unsloth.AdapterConfig("test-lora", "lora", ["q_proj", "v_proj"],
                                     rank=8, alpha=16.0)
        adapter = unsloth.create_adapter(cfg)
        params = adapter.trainable_params()
        # 2 targets * 2 matrices * 8 * 8 = 256
        self.assertEqual(params, 2 * 8 * 8 * 2)

    def test_create_adapter_bad_type(self):
        cfg = unsloth.AdapterConfig("test-bad", "ghost", ["q_proj"], rank=8)
        with self.assertRaises(unsloth.UnslothError) as ctx:
            unsloth.create_adapter(cfg)
        self.assertEqual(ctx.exception.code, "bad_adapter_type")


class ToolTests(UnslothCase):
    def test_check_op(self):
        self.assertIn("UNSLOTH LAYER", unsloth.tool_unsloth(op="check"))

    def test_version_op(self):
        self.assertIn("v1.0.0", unsloth.tool_unsloth(op="version"))

    def test_adapters_op(self):
        out = unsloth.tool_unsloth(op="adapters")
        self.assertIn("lora", out)
        self.assertIn("ia3", out)
        self.assertIn("prefix", out)
        self.assertIn("qlora", out)

    def test_config_add_op(self):
        out = unsloth.tool_unsloth(op="adapter_add", adapter_name="test-lora",
                                    adapter_type="lora",
                                    target_modules="q_proj,v_proj",
                                    rank=8, alpha=16.0, dropout=0.1,
                                    prefix_length=5)
        self.assertIn("✅", out)
        self.assertIn("test-lora", out)

    def test_config_add_bad_type(self):
        out = unsloth.tool_unsloth(op="adapter_add", adapter_name="test-bad",
                                    adapter_type="ghost",
                                    target_modules="q_proj", rank=8)
        self.assertIn("❌", out)

    def test_config_show_op(self):
        unsloth.tool_unsloth(op="adapter_add", adapter_name="show-lora",
                              adapter_type="lora",
                              target_modules="q_proj", rank=8)
        out = unsloth.tool_unsloth(op="adapter_show", adapter_name="show-lora")
        self.assertIn("show-lora", out)
        self.assertIn("lora", out)

    def test_config_remove_op(self):
        unsloth.tool_unsloth(op="adapter_add", adapter_name="tmp-lora",
                              adapter_type="lora", target_modules="q_proj", rank=8)
        out = unsloth.tool_unsloth(op="adapter_remove", adapter_name="tmp-lora")
        self.assertIn("removed", out)

    def test_forward_op(self):
        unsloth.tool_unsloth(op="adapter_add", adapter_name="fwd-lora",
                              adapter_type="lora",
                              target_modules="q_proj", rank=8)
        out = unsloth.tool_unsloth(op="forward", adapter_id="adapter_1",
                                    X_json="[[1,2,3],[4,5,6]]",
                                    target="q_proj")
        self.assertIn("forward", out.lower())

    def test_score_op(self):
        unsloth.tool_unsloth(op="adapter_add", adapter_name="score-lora",
                              adapter_type="lora",
                              target_modules="q_proj", rank=8)
        out = unsloth.tool_unsloth(op="score", adapter_id="adapter_1",
                                    X_json="[[1,2,3],[4,5,6]]",
                                    y_json="[0,1]", metric="accuracy")
        self.assertIn("score", out.lower())

    def test_clean_dry(self):
        out = unsloth.tool_unsloth(op="clean")
        self.assertIn("DRY-RUN", out)

    def test_never_raises(self):
        for kw in ({"op": "forward", "adapter_id": "ghost", "X_json": "[[1]]"},
                   {"op": "score", "adapter_id": "ghost",
                    "X_json": "[[1]]", "y_json": "[0]"}):
            out = unsloth.tool_unsloth(**kw)
            self.assertIn("❌", out)


class DispatcherTests(UnslothCase):
    def test_non_prefix(self):
        self.assertIsNone(unsloth.handle_unsloth_command("langfuse check"))
        self.assertIsNone(unsloth.handle_unsloth_command("sklearn check"))

    def test_unsloth_route(self):
        self.assertIn("UNSLOTH LAYER", unsloth.handle_unsloth_command("unsloth"))

    def test_adapters_route(self):
        self.assertIn("ADAPTERS",
                      unsloth.handle_unsloth_command("unsloth adapters"))

    def test_config_add_route(self):
        self.assertIn("✅", unsloth.handle_unsloth_command(
            "unsloth adapter add test-route lora q_proj,v_proj 8"))

    def test_forward_route(self):
        unsloth.handle_unsloth_command("unsloth adapter add fwd-route lora q_proj 8")
        self.assertIn("forward", unsloth.handle_unsloth_command(
            "unsloth forward adapter_1 [[1,2,3]] q_proj").lower())

    def test_score_route(self):
        unsloth.handle_unsloth_command("unsloth adapter add score-route lora q_proj 8")
        self.assertIn("score", unsloth.handle_unsloth_command(
            "unsloth score adapter_1 [[1,2,3]] [0,1]").lower())

    def test_stats_route(self):
        self.assertIn("adapters", unsloth.handle_unsloth_command("unsloth stats"))

    def test_report_route(self):
        self.assertIn("adapters", unsloth.handle_unsloth_command("unsloth report"))

    def test_clean_route(self):
        self.assertIn("DRY-RUN", unsloth.handle_unsloth_command("unsloth clean"))

    def test_unknown_sub(self):
        self.assertIn("unsloth ops", unsloth.handle_unsloth_command("unsloth bogus"))


if __name__ == "__main__":
    unittest.main()
