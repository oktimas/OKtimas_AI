import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import unittest
from unittest.mock import Mock, patch

from brain.universal_llm import UniversalLLM


class ProviderAuthHeaderTests(unittest.TestCase):
    def test_rest_provider_requests_use_selected_bearer_key(self):
        llm = UniversalLLM()
        methods = (
            "_groq",
            "_cerebras",
            "_mistral",
            "_huggingface",
            "_cohere",
            "_openrouter",
            "_together",
        )
        response = Mock(status_code=200)
        response.json.return_value = {
            "choices": [{"message": {"content": '{"answer": "ok"}'}}],
            "message": {"content": [{"text": '{"answer": "ok"}'}]},
        }

        for method_name in methods:
            with self.subTest(provider_method=method_name):
                with patch(
                    "brain.universal_llm.requests.post", return_value=response
                ) as post:
                    result = getattr(llm, method_name)("prompt", "selected-test-key")

                self.assertEqual(result, {"answer": "ok"})
                self.assertEqual(
                    post.call_args.kwargs["headers"]["Authorization"],
                    "Bearer selected-test-key",
                )


if __name__ == "__main__":
    unittest.main()
