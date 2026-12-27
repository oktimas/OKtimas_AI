"""Focused tests for DeepSeek-V3's local vLLM adapter."""

import unittest
from unittest.mock import patch


class DeepSeekV3IntegrationTests(unittest.TestCase):
    def test_info_reports_separate_code_and_model_licenses(self):
        from brain.deepseek_v3_integration import deepseek_v3_get_info

        info = deepseek_v3_get_info()

        self.assertEqual(info["code_license"], "MIT")
        self.assertEqual(info["model_license"], "DeepSeek License Agreement")
        self.assertFalse(info["model_weights_downloaded"])
        self.assertIn("loopback-only", info["network_scope"])

    def test_runtime_status_uses_vllm_and_checks_requested_model(self):
        from brain.deepseek_v3_integration import deepseek_v3_runtime_status

        with patch(
            "brain.vllm_integration.vllm_runtime_status",
            return_value={
                "available": True,
                "base_url": "http://localhost:8000",
                "models": ["deepseek-v3-local"],
                "model_count": 1,
            },
        ) as status:
            result = deepseek_v3_runtime_status(model_id="deepseek-v3-local")

        self.assertTrue(result["model_served"])
        self.assertEqual(result["model_family"], "DeepSeek-V3")
        status.assert_called_once_with(
            base_url="http://localhost:8000",
            timeout=10.0,
        )

    def test_chat_reuses_local_vllm_adapter(self):
        from brain.deepseek_v3_integration import deepseek_v3_chat

        with patch(
            "brain.vllm_integration.vllm_chat",
            return_value={"model": "ds-v3", "response": "hello"},
        ) as chat:
            result = deepseek_v3_chat(
                model_id="ds-v3",
                message="hi",
                system="Be concise",
                max_tokens=32,
            )

        self.assertEqual(result["model_family"], "DeepSeek-V3")
        self.assertEqual(result["response"], "hello")
        chat.assert_called_once_with(
            model="ds-v3",
            message="hi",
            system="Be concise",
            base_url="http://localhost:8000",
            timeout=60.0,
            max_tokens=32,
        )

    def test_chat_requires_a_served_model_identifier(self):
        from brain.deepseek_v3_integration import deepseek_v3_chat

        with self.assertRaisesRegex(ValueError, "model_id"):
            deepseek_v3_chat(model_id="")

    def test_active_registry_exposes_deepseek_tools(self):
        from brain.tool_registry import TOOLS, validate_tool_arguments

        self.assertIn("deepseek_v3", TOOLS)
        self.assertIn("deepseek_v3_chat", TOOLS)
        self.assertIn("deepseek_v3_info", TOOLS)
        self.assertIsNone(
            validate_tool_arguments(
                "deepseek_v3_chat",
                {"model_id": "deepseek-v3-local", "message": "hello"},
            )
        )


if __name__ == "__main__":
    unittest.main()
