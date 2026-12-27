"""Tests for vllm integration."""

import unittest
from unittest.mock import patch


class VLLMIntegrationTests(unittest.TestCase):
    """Integration tests for VLLM."""

    def test_is_vllm_available(self):
        """Test is_vllm_available function."""
        from brain.vllm_integration import is_vllm_available
        result = is_vllm_available()
        self.assertIsInstance(result, bool)

    def test_vllm_get_info(self):
        """Test vllm_get_info function."""
        from brain.vllm_integration import vllm_get_info
        result = vllm_get_info()
        self.assertIsInstance(result, dict)

    def test_local_runtime_status_and_models(self):
        from brain import vllm_integration as vl

        with patch.object(vl, "_local_api_request", return_value={
                "data": [{"id": "Qwen/Qwen3-8B"}, {"id": "llama3"}]}):
            status = vl.vllm_runtime_status()
            models = vl.vllm_list_models()

        self.assertEqual(status["models"], ["Qwen/Qwen3-8B", "llama3"])
        self.assertEqual(status["model_count"], 2)
        self.assertEqual(len(models["models"]), 2)

    def test_chat_and_generate_use_openai_compatible_payloads(self):
        from brain import vllm_integration as vl

        with patch.object(vl, "_local_api_request", side_effect=[
                {"model": "qwen", "choices": [{
                    "message": {"content": "hello"},
                    "finish_reason": "stop"}]},
                {"model": "qwen", "choices": [{
                    "text": "generated", "finish_reason": "stop"}]},
        ]) as open_url:
            chat = vl.vllm_chat("qwen", "hi", system="Be concise")
            generated = vl.vllm_generate("qwen", "prompt")

        self.assertEqual(chat["response"], "hello")
        self.assertEqual(generated["response"], "generated")
        chat_request = open_url.call_args_list[0].args
        self.assertEqual(chat_request[:2],
                         ("POST", "/v1/chat/completions"))
        self.assertEqual(chat_request[4]["messages"], [
            {"role": "system", "content": "Be concise"},
            {"role": "user", "content": "hi"},
        ])

    def test_non_loopback_endpoint_is_rejected(self):
        from brain.vllm_integration import (
            VLLMIntegrationError,
            vllm_runtime_status,
        )

        with self.assertRaises(VLLMIntegrationError):
            vllm_runtime_status("http://example.com:8000")

    def test_http_failure_is_explicit(self):
        from brain.vllm_integration import (
            LocalLLMHTTPError,
            VLLMIntegrationError,
            vllm_runtime_status,
        )

        with patch("brain.vllm_integration.request_json",
                   side_effect=LocalLLMHTTPError("HTTP 503")):
            with self.assertRaisesRegex(VLLMIntegrationError, "HTTP 503"):
                vllm_runtime_status()

    def test_registry_dispatches_live_calls(self):
        from brain.tool_registry import TOOLS
        from brain import vllm_integration as vl

        with patch.object(vl, "_local_api_request", return_value={
                "model": "qwen", "choices": [{
                    "message": {"content": "registry response"}}]}):
            result = TOOLS["vllm"]["func"](
                op="live_chat", model_id="qwen", message="hello")

        self.assertEqual(result["response"], "registry response")


if __name__ == "__main__":
    unittest.main()
