"""Tests for llama_cpp integration."""

import unittest
from unittest.mock import patch


class LlamaCppIntegrationTests(unittest.TestCase):
    """Integration tests for llama.cpp."""

    def test_is_llama_cpp_available(self):
        """Test is_llama_cpp_available function."""
        from brain.llama_cpp_integration import is_llama_cpp_available
        result = is_llama_cpp_available()
        self.assertIsInstance(result, bool)

    def test_llama_cpp_get_info(self):
        """Test llama_cpp_get_info function."""
        from brain.llama_cpp_integration import llama_cpp_get_info
        result = llama_cpp_get_info()
        self.assertIsInstance(result, dict)
        self.assertEqual(result["license"], "MIT")
        self.assertIn("ggml-org/llama.cpp", result["repo"])
        self.assertIn("llama_cpp_chat", result["capabilities"])

    def test_local_status_and_model_list(self):
        from brain import llama_cpp_integration as lc

        with patch.object(lc, "_api_request", return_value={
                "data": [{"id": "qwen3"}, {"id": "llama3"}]}):
            status = lc.llama_cpp_runtime_status()
            models = lc.llama_cpp_list_models()

        self.assertEqual(status["models"], ["qwen3", "llama3"])
        self.assertEqual(status["model_count"], 2)
        self.assertEqual(len(models["models"]), 2)

    def test_chat_and_generate_use_openai_compatible_payloads(self):
        from brain import llama_cpp_integration as lc

        with patch.object(lc, "_api_request", side_effect=[
                {"model": "qwen3", "choices": [{
                    "message": {"content": "chat result"},
                    "finish_reason": "stop"}]},
                {"model": "qwen3", "choices": [{
                    "text": "generated result",
                    "finish_reason": "stop"}]},
                {"model": "qwen3", "choices": [{
                    "text": "generated result"}]},
        ]) as api_request:
            chat = lc.llama_cpp_chat(
                "qwen3", "hi", system="Concise", max_tokens=64)
            generated = lc.llama_cpp_complete(
                "qwen3", "prompt", max_tokens=24)
            generated_text = lc.llama_cpp_generate("prompt", "qwen3")

        self.assertEqual(chat["response"], "chat result")
        self.assertEqual(generated["response"], "generated result")
        chat_payload = api_request.call_args_list[0].args[4]
        self.assertEqual(chat_payload["max_tokens"], 64)
        self.assertEqual(chat_payload["messages"], [
            {"role": "system", "content": "Concise"},
            {"role": "user", "content": "hi"},
        ])
        self.assertEqual(generated_text, "generated result")

    def test_non_loopback_endpoint_and_server_failures_are_explicit(self):
        from brain.llama_cpp_integration import (
            LlamaCppIntegrationError,
            llama_cpp_runtime_status,
        )
        from brain import llama_cpp_integration as lc

        with self.assertRaises(LlamaCppIntegrationError):
            llama_cpp_runtime_status("http://example.com:8080")

        with patch.object(lc, "_api_request",
                          side_effect=LlamaCppIntegrationError("HTTP 503")):
            with self.assertRaisesRegex(LlamaCppIntegrationError, "HTTP 503"):
                lc.llama_cpp_runtime_status()

    def test_registry_live_dispatch(self):
        from brain.tool_registry import TOOLS
        from brain import llama_cpp_integration as lc

        with patch.object(lc, "_api_request", return_value={
                "model": "qwen3", "choices": [{
                    "message": {"content": "registry result"}}]}):
            result = TOOLS["llama_cpp"]["func"](
                op="live_chat", model_id="qwen3", message="hello")

        self.assertEqual(result["response"], "registry result")

    def test_memory_bridge_uses_oktimas_memory(self):
        from brain import llama_cpp_integration as lc

        with patch("brain.memory_layer.mem_add", return_value="stored") as add:
            self.assertEqual(
                lc.llama_cpp_memory_add("remember this", "llama-test"),
                "stored")
        add.assert_called_once_with("remember this", ns="llama-test")

        with patch("brain.memory_layer.mem_search",
                   return_value="M-1: remembered text") as search:
            rows = lc.llama_cpp_memory_search(
                "remembered", "llama-test", 2)
        search.assert_called_once_with("remembered", ns="llama-test", k=2)
        self.assertEqual(rows, [{"text": "remembered text"}])


if __name__ == "__main__":
    unittest.main()
