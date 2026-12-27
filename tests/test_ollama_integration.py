"""Ollama integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import ollama_integration as ol


class OllamaIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_ollama_get_info(self):
        info = ol.ollama_get_info()
        self.assertEqual(info["name"], "Ollama")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("ollama/ollama", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_ollama_memory_add_and_search(self):
        import time
        res = ol.ollama_memory_add(
            "Ollama test entry " + str(time.time()),
            namespace="ol_test")
        self.assertIn("MEMORY", res)
        rows = ol.ollama_memory_search(
            "Ollama", namespace="ol_test", k=2)
        self.assertIsInstance(rows, list)

    def test_local_runtime_lists_installed_models(self):
        client = Mock()
        client.list.return_value = {
            "models": [{"name": "qwen3:8b"}, {"model": "llama3:latest"}]
        }
        fake_ollama = SimpleNamespace(Client=Mock(return_value=client))
        with patch.object(ol, "ollama", fake_ollama):
            status = ol.ollama_runtime_status()
            models = ol.ollama_list_models()

        self.assertEqual(status["models"], ["qwen3:8b", "llama3:latest"])
        self.assertEqual(status["model_count"], 2)
        self.assertEqual(len(models["models"]), 2)

    def test_local_runtime_chat_and_generate(self):
        client = Mock()
        client.chat.return_value = {
            "model": "qwen3:8b",
            "message": {"content": "hello"},
            "done": True,
            "eval_count": 4,
        }
        client.generate.return_value = {
            "model": "qwen3:8b", "response": "completion", "done": True,
        }
        fake_ollama = SimpleNamespace(Client=Mock(return_value=client))
        with patch.object(ol, "ollama", fake_ollama):
            chat = ol.ollama_chat("qwen3:8b", "hi", system="Be concise")
            generated = ol.ollama_generate("qwen3:8b", "prompt")

        self.assertEqual(chat["response"], "hello")
        self.assertEqual(generated["response"], "completion")
        client.chat.assert_called_once_with(
            model="qwen3:8b",
            messages=[{"role": "system", "content": "Be concise"},
                      {"role": "user", "content": "hi"}])
        client.generate.assert_called_once_with(
            model="qwen3:8b", prompt="prompt", system="")

    def test_runtime_rejects_non_loopback_hosts(self):
        with self.assertRaises(ol.OllamaIntegrationError):
            ol.create_ollama_client("http://example.com:11434")

    def test_runtime_surfaces_unavailable_server(self):
        client = Mock()
        client.list.side_effect = ConnectionError("server unavailable")
        fake_ollama = SimpleNamespace(Client=Mock(return_value=client))
        with patch.object(ol, "ollama", fake_ollama):
            with self.assertRaisesRegex(ol.OllamaIntegrationError,
                                        "Ollama list failed"):
                ol.ollama_runtime_status()

    def test_registry_live_operation_dispatch(self):
        from brain.tool_registry import TOOLS

        client = Mock()
        client.chat.return_value = {
            "model": "qwen3:8b", "message": {"content": "native"},
        }
        fake_ollama = SimpleNamespace(Client=Mock(return_value=client))
        with patch.object(ol, "ollama", fake_ollama):
            result = TOOLS["ollama"]["func"](
                op="live_chat", model_id="qwen3:8b", message="hello")
        self.assertEqual(result["response"], "native")


if __name__ == "__main__":
    unittest.main()
