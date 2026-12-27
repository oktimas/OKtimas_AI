import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import unittest
from unittest.mock import Mock, patch

from brain.key_manager import KeyManager
from brain.universal_llm import UniversalLLM


class FakeKeyManager:
    def __init__(self, keys, order):
        self.keys = keys
        self.order = order
        self.current = {provider: 0 for provider in keys}
        self.failed = []
        self.succeeded = []

    def get_order(self):
        return self.order

    def get_key(self, provider):
        keys = self.keys[provider]
        return keys[self.current[provider] % len(keys)]

    def mark_failed(self, provider, key):
        self.failed.append((provider, key))
        keys = self.keys[provider]
        self.current[provider] = (keys.index(key) + 1) % len(keys)

    def mark_success(self, provider, key):
        self.succeeded.append((provider, key))


class ProviderFailoverTests(unittest.TestCase):
    def setUp(self):
        self.load_cache_patch = patch.object(UniversalLLM, "_load_cache", return_value={})
        self.load_cache_patch.start()
        self.save_cache_patch = patch.object(UniversalLLM, "_save_cache", return_value=None)
        self.save_cache_patch.start()
        self.load_health_patch = patch.object(UniversalLLM, "_load_health", return_value={})
        self.load_health_patch.start()
        self.save_health_patch = patch.object(UniversalLLM, "_save_health", return_value=None)
        self.save_health_patch.start()

    def tearDown(self):
        self.save_health_patch.stop()
        self.load_health_patch.stop()
        self.save_cache_patch.stop()
        self.load_cache_patch.stop()

    def test_rotates_configured_keys_before_switching_provider(self):
        manager = FakeKeyManager(
            {"GROQ": ["first-key", "second-key"]},
            ["GROQ"],
        )
        llm = UniversalLLM()
        llm._try_provider = Mock(side_effect=[None, {"answer": "ok"}])

        with patch("brain.universal_llm.key_manager", manager):
            result = llm.ask("prompt")

        self.assertEqual(result, {"answer": "ok"})
        self.assertEqual(manager.failed, [("GROQ", "first-key")])
        self.assertEqual(manager.succeeded, [("GROQ", "second-key")])
        self.assertEqual(
            llm._try_provider.call_args_list[0].args,
            ("GROQ", "prompt", True, "first-key"),
        )
        self.assertEqual(
            llm._try_provider.call_args_list[1].args,
            ("GROQ", "prompt", True, "second-key"),
        )

    def test_moves_to_next_provider_after_all_keys_fail(self):
        manager = FakeKeyManager(
            {"GROQ": ["first-key", "second-key"], "CEREBRAS": ["third-key"]},
            ["GROQ", "CEREBRAS"],
        )
        llm = UniversalLLM()
        llm._try_provider = Mock(side_effect=[None, None, {"answer": "fallback"}])

        with patch("brain.universal_llm.key_manager", manager):
            result = llm.ask("prompt")

        self.assertEqual(result, {"answer": "fallback"})
        self.assertEqual(
            manager.failed,
            [("GROQ", "first-key"), ("GROQ", "second-key")],
        )
        self.assertEqual(manager.succeeded, [("CEREBRAS", "third-key")])

    def test_private_requests_bypass_persistent_response_cache(self):
        manager = FakeKeyManager({"GROQ": ["private-key"]}, ["GROQ"])
        llm = UniversalLLM()
        llm._try_provider = Mock(return_value="private reply")
        llm._save_cache = Mock()

        with patch("brain.universal_llm.key_manager", manager):
            result = llm.ask_private("private email content", json_mode=False)

        self.assertEqual(result, "private reply")
        self.assertEqual(llm._cache, {})
        llm._save_cache.assert_not_called()
        self.assertEqual(
            llm._try_provider.call_args.args,
            ("GROQ", "private email content", False, "private-key"),
        )

    def test_ask_stream_delivers_provider_sse_tokens_as_they_arrive(self):
        manager = FakeKeyManager({"GROQ": ["stream-key"]}, ["GROQ"])
        llm = UniversalLLM()
        chunks = [
            b'data: {"choices":[{"delta":{"content":"Hello"}}]}',
            b'data: {"choices":[{"delta":{"content":" world"}}]}',
            b"data: [DONE]",
        ]
        response = Mock(status_code=200)
        response.iter_lines.return_value = iter(chunks)
        response.close = Mock()
        llm._record = Mock()
        received = []

        with (
            patch("brain.universal_llm.key_manager", manager),
            patch("brain.universal_llm.requests.post", return_value=response) as post,
        ):
            result = llm.ask_stream(
                "say hello", on_chunk=received.append, json_mode=False
            )

        self.assertEqual(result, "Hello world")
        self.assertEqual(received, ["Hello", " world"])
        self.assertTrue(post.call_args.kwargs["json"]["stream"])
        self.assertTrue(post.call_args.kwargs["stream"])
        response.close.assert_called_once_with()
        self.assertEqual(manager.succeeded, [("GROQ", "stream-key")])

    def test_ask_stream_does_not_duplicate_partial_output_after_disconnect(self):
        manager = FakeKeyManager({"GROQ": ["stream-key"]}, ["GROQ"])
        llm = UniversalLLM()
        response = Mock(status_code=200)
        response.iter_lines.side_effect = [
            iter([b'data: {"choices":[{"delta":{"content":"partial"}}]}']),
            OSError("connection dropped"),
        ]
        llm._record = Mock()
        received = []

        with (
            patch("brain.universal_llm.key_manager", manager),
            patch("brain.universal_llm.requests.post", return_value=response),
            patch.object(llm, "ask", return_value="fallback") as fallback,
        ):
            with self.assertRaisesRegex(RuntimeError, "interrupted after partial"):
                llm.ask_stream("prompt", on_chunk=received.append, json_mode=False)

        self.assertEqual(received, ["partial"])
        fallback.assert_not_called()

    def test_success_clears_failure_cooldown_for_that_key(self):
        manager = KeyManager.__new__(KeyManager)
        manager.keys = {"GROQ": ["first-key", "second-key"]}
        manager.current = {"GROQ": 0}
        manager.failures = {"second-key": object()}

        manager.mark_success("groq", "second-key")

        self.assertEqual(manager.current["GROQ"], 1)
        self.assertNotIn("second-key", manager.failures)


if __name__ == "__main__":
    unittest.main()
