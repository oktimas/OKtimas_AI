"""LiteLLM integration tests."""
import os
import sys
import unittest
from unittest.mock import Mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import litellm_integration as litellm
from tools.litellm_tool import OKTIMAS_LiteLLM, LiteLLMConfig


class LiteLLMIntegrationTests(unittest.TestCase):
    def setUp(self):
        self._orig_available = litellm._LITELLM_AVAILABLE
        self._orig_sdk = litellm._litellm

    def tearDown(self):
        litellm._LITELLM_AVAILABLE = self._orig_available
        litellm._litellm = self._orig_sdk

    def test_not_available_by_default(self):
        litellm._LITELLM_AVAILABLE = False
        self.assertFalse(litellm.is_litellm_available())

    def test_get_info_returns_dict(self):
        info = litellm.litellm_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "LiteLLM")
        self.assertEqual(info["repo"], "https://github.com/BerriAI/litellm")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("available", info)
        self.assertIn("capabilities", info)

    def test_client_creation_fails_explicitly_when_unavailable(self):
        litellm._LITELLM_AVAILABLE = False
        litellm._litellm = None
        with self.assertRaisesRegex(RuntimeError, "LiteLLM is not installed"):
            litellm.create_litellm_client("openai/gpt-4o-mini")

    def test_client_is_lazy_and_bound_to_completion(self):
        sdk = Mock()
        with unittest.mock.patch.object(litellm, "_litellm", sdk):
            client = litellm.create_litellm_client(
                "openai/gpt-4o-mini", timeout=5
            )

        self.assertTrue(callable(client))
        sdk.completion.assert_not_called()
        client(messages=[{"role": "user", "content": "hello"}])
        sdk.completion.assert_called_once_with(
            timeout=5,
            model="openai/gpt-4o-mini",
            messages=[{"role": "user", "content": "hello"}],
        )

    def test_provider_credentials_are_not_accepted_as_call_options(self):
        sdk = Mock()
        with unittest.mock.patch.object(litellm, "_litellm", sdk):
            with self.assertRaisesRegex(ValueError, "Provider credentials"):
                litellm.create_litellm_client(
                    "openai/gpt-4o-mini", api_key="must-not-be-accepted"
                )
            with self.assertRaisesRegex(ValueError, "Provider credentials"):
                litellm.litellm_chat(
                    [{"role": "user", "content": "hello"}],
                    "openai/gpt-4o-mini",
                    api_key="must-not-be-accepted",
                )
        sdk.completion.assert_not_called()

    def test_chat_calls_sdk_and_returns_structured_response(self):
        response = {"choices": [{"message": {"content": "hello"}}]}
        sdk = Mock()
        sdk.completion.return_value = response
        with unittest.mock.patch.object(litellm, "_litellm", sdk):
            result = litellm.litellm_chat(
                [{"role": "user", "content": "hi"}],
                "openai/gpt-4o-mini",
                max_tokens=50,
            )

        self.assertEqual(result, response)
        sdk.completion.assert_called_once_with(
            model="openai/gpt-4o-mini",
            messages=[{"role": "user", "content": "hi"}],
            max_tokens=50,
        )

    def test_chat_validates_model_messages_and_streaming(self):
        with unittest.mock.patch.object(litellm, "_litellm", Mock()):
            with self.assertRaisesRegex(ValueError, "model must"):
                litellm.litellm_chat([{"role": "user"}], "",)
            with self.assertRaisesRegex(ValueError, "messages must"):
                litellm.litellm_chat([], "openai/gpt-4o-mini")
            with self.assertRaisesRegex(ValueError, "each message"):
                litellm.litellm_chat(["bad"], "openai/gpt-4o-mini")
            with self.assertRaisesRegex(ValueError, "streaming"):
                litellm.litellm_chat(
                    [{"role": "user"}], "openai/gpt-4o-mini", stream=True
                )

    def test_registry_dispatch_chat_accepts_text_or_messages(self):
        with unittest.mock.patch.object(
            litellm, "litellm_chat", return_value={"choices": []}
        ) as chat:
            result = litellm.litellm_tool_dispatch(
                "chat", text="hello", model="openai/gpt-4o-mini", max_tokens=25, allow_network=True
            )

        self.assertEqual(result, {"choices": []})
        chat.assert_called_once_with(
            messages=[{"role": "user", "content": "hello"}],
            model="openai/gpt-4o-mini",
            max_tokens=25,
        )

    def test_compatibility_wrapper_uses_native_adapter_without_installing(self):
        wrapper = OKTIMAS_LiteLLM(
            LiteLLMConfig(model_name="openai/gpt-4o-mini")
        )
        response = {
            "choices": [{"message": {"content": "answer"}}],
        }
        with unittest.mock.patch.object(
            litellm, "is_litellm_available", return_value=True
        ), unittest.mock.patch.object(
            litellm, "litellm_chat", return_value=response
        ) as chat:
            result = wrapper.generate_response("question", context="context", allow_network=True)

        self.assertEqual(result, "answer")
        chat.assert_called_once_with(
            [
                {"role": "system", "content": "context"},
                {"role": "user", "content": "question"},
            ],
            "openai/gpt-4o-mini",
        )

    def test_memory_add_search_works(self):
        result = litellm.litellm_memory_add("LiteLLM test memory entry")
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

        results = litellm.litellm_memory_search("LiteLLM test")
        self.assertIsInstance(results, list)

    def test_capabilities_listed(self):
        info = litellm.litellm_get_info()
        caps = info["capabilities"]
        self.assertIn("is_litellm_available", caps)
        self.assertIn("create_litellm_client", caps)
        self.assertIn("litellm_chat", caps)
        self.assertIn("litellm_memory_add", caps)
        self.assertIn("litellm_memory_search", caps)


if __name__ == "__main__":
    unittest.main()