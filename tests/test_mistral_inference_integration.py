"""Tests for the local-only Mistral Inference adapter."""

import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from brain import mistral_inference_integration as mi


class MistralInferenceIntegrationTests(unittest.TestCase):
    def setUp(self):
        mi.mistral_inference_clear_cache()
        self.addCleanup(mi.mistral_inference_clear_cache)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.model_dir = Path(self.temp.name)
        (self.model_dir / "tekken.json").write_text("{}", encoding="utf-8")

    def test_info_reports_archived_code_and_model_license_separation(self):
        info = mi.mistral_inference_get_info()

        self.assertEqual(info["license"], "Apache-2.0")
        self.assertTrue(info["archived"])
        self.assertFalse(info["model_downloads"])
        self.assertIn("model-specific", info["model_license_note"])

    def test_requires_model_license_review_before_backend_loading(self):
        with patch.object(mi, "_load_backend") as load:
            with self.assertRaises(PermissionError):
                mi.mistral_inference_chat(str(self.model_dir), "hello")
        load.assert_not_called()

    def test_requires_explicit_model_directory(self):
        with self.assertRaisesRegex(ValueError, "non-empty"):
            mi.mistral_inference_chat(
                "",
                "hello",
                model_license_confirmed=True,
            )

    def test_requires_confirmation_before_loading_weights(self):
        with patch.object(mi, "_load_backend") as load:
            with self.assertRaisesRegex(RuntimeError, "confirm_load=yes"):
                mi.mistral_inference_chat(
                    str(self.model_dir),
                    "hello",
                    model_license_confirmed=True,
                )
        load.assert_not_called()

    def test_local_chat_uses_official_runtime_and_caches_one_model(self):
        tokenizer = SimpleNamespace(
            instruct_tokenizer=SimpleNamespace(
                tokenizer=SimpleNamespace(eos_id=9, decode=lambda tokens: "answer")
            ),
            encode_chat_completion=lambda request: SimpleNamespace(tokens=[1, 2]),
        )
        model = object()
        generate = MagicMock(return_value=([3, 4], None))
        backend = (
            SimpleNamespace(from_file=lambda path: tokenizer),
            SimpleNamespace(from_folder=lambda path: model),
            generate,
            lambda **kwargs: kwargs,
            lambda **kwargs: kwargs,
        )

        with patch.object(mi, "_load_backend", return_value=backend) as load:
            result = mi.mistral_inference_chat(
                str(self.model_dir),
                "hello",
                confirm_load="yes",
                model_license_confirmed=True,
                max_new_tokens=12,
            )
            again = mi.mistral_inference_chat(
                str(self.model_dir),
                "hello again",
                model_license_confirmed=True,
                max_new_tokens=12,
            )

        self.assertEqual(result["response"], "answer")
        self.assertFalse(result["network_used"])
        self.assertEqual(again["response"], "answer")
        load.assert_called_once_with()
        generate.assert_called_with(
            [[1, 2]], model, max_tokens=12, temperature=0.0, eos_id=9
        )

    def test_rejects_tokenizer_path_outside_model_directory(self):
        outside = self.model_dir.parent / "outside.json"
        outside.write_text("{}", encoding="utf-8")
        self.addCleanup(outside.unlink)

        with self.assertRaisesRegex(ValueError, "inside model_dir"):
            mi.mistral_inference_chat(
                str(self.model_dir),
                "hello",
                tokenizer_file=str(outside),
                model_license_confirmed=True,
            )

    def test_active_registry_exposes_mistral_tools(self):
        from brain.tool_registry import TOOLS, validate_tool_arguments

        self.assertIn("mistral_inference_info", TOOLS)
        self.assertIn("mistral_inference_chat", TOOLS)
        self.assertIn("mistral_inference_clear_cache", TOOLS)
        self.assertIsNone(
            validate_tool_arguments(
                "mistral_inference_chat",
                {
                    "model_dir": str(self.model_dir),
                    "prompt": "hello",
                    "model_license_confirmed": True,
                },
            )
        )


if __name__ == "__main__":
    unittest.main()
