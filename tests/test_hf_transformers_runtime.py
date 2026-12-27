"""Focused tests for the local-only Hugging Face Transformers adapter."""

import os
import sys
import unittest
from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import hf_transformers_runtime as hf


class FakeTensor:
    shape = (1, 2)

    def to(self, device):
        return self

    def detach(self):
        return self

    def cpu(self):
        return self

    def tolist(self):
        return [[0.0, 2.0]]


class FakeTokenizer:
    def __call__(self, text, **kwargs):
        self.options = kwargs
        return {"input_ids": FakeTensor(), "attention_mask": FakeTensor()}

    def apply_chat_template(self, messages, **kwargs):
        self.chat_template_options = (messages, kwargs)
        return "formatted Qwen3 conversation"

    def decode(self, tokens, skip_special_tokens):
        return "generated text"


class FakeModel:
    def __init__(self):
        self.config = SimpleNamespace(id2label={0: "negative", 1: "positive"})
        self.generate_options = None

    def to(self, device):
        self.device = device

    def eval(self):
        return None

    def generate(self, **kwargs):
        self.generate_options = kwargs
        return [[10, 11, 12]]

    def __call__(self, **kwargs):
        return SimpleNamespace(logits=FakeTensor())


class FakeModelFactory:
    def __init__(self, model):
        self.model = model
        self.options = None

    def from_pretrained(self, model_id, **kwargs):
        self.options = (model_id, kwargs)
        return self.model


class FakeTokenizerFactory:
    def __init__(self, tokenizer):
        self.tokenizer = tokenizer
        self.options = None

    def from_pretrained(self, model_id, **kwargs):
        self.options = (model_id, kwargs)
        return self.tokenizer


class FakeTorch:
    class cuda:
        @staticmethod
        def is_available():
            return False

    @staticmethod
    def inference_mode():
        return nullcontext()


class TransformersRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(hf.hf_transformers_clear_cache)
        hf.hf_transformers_clear_cache()
        self.model = FakeModel()
        self.tokenizer = FakeTokenizer()
        self.tokenizer_factory = FakeTokenizerFactory(self.tokenizer)
        self.model_factory = FakeModelFactory(self.model)
        self.backend = (
            FakeTorch,
            SimpleNamespace(
                AutoTokenizer=self.tokenizer_factory,
                AutoModelForCausalLM=self.model_factory,
                AutoModelForSeq2SeqLM=self.model_factory,
                AutoModelForSequenceClassification=self.model_factory,
            ),
        )

    def test_info_reports_upstream_and_no_download_policy(self):
        info = hf.hf_transformers_info()
        self.assertEqual(info["upstream"], "https://github.com/huggingface/transformers")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertFalse(info["model_downloads"])

    def test_inference_requires_confirmation_before_loading_weights(self):
        with patch.object(hf, "_load_backend", return_value=self.backend) as load:
            with self.assertRaisesRegex(RuntimeError, "confirm=yes"):
                hf.hf_transformers_infer("cached/model", "hello")
        load.assert_not_called()

    def test_generation_is_local_only_and_disables_remote_code(self):
        with patch.object(hf, "_load_backend", return_value=self.backend):
            result = hf.hf_transformers_infer(
                "cached/model",
                "hello",
                confirm="yes",
                max_new_tokens=17,
            )

        self.assertEqual(result["text"], "generated text")
        self.assertEqual(result["device"], "cpu")
        expected = {
            "local_files_only": True,
            "trust_remote_code": False,
        }
        self.assertEqual(self.tokenizer_factory.options, ("cached/model", expected))
        self.assertEqual(self.model_factory.options, ("cached/model", expected))
        self.assertEqual(self.model.generate_options["max_new_tokens"], 17)
        self.assertFalse(self.model.generate_options["do_sample"])

    def test_classification_returns_label_and_probabilities(self):
        with patch.object(hf, "_load_backend", return_value=self.backend):
            result = hf.hf_transformers_infer(
                "cached/classifier",
                "positive sentiment",
                task="text-classification",
                confirm="yes",
            )

        self.assertEqual(result["label"], "positive")
        self.assertAlmostEqual(sum(result["scores"]), 1.0)

    def test_qwen3_chat_uses_native_template_and_thinking_switch(self):
        messages = [{"role": "user", "content": "Hello"}]
        with patch.object(hf, "_load_backend", return_value=self.backend):
            result = hf.qwen3_chat(
                "cached/qwen3",
                messages,
                enable_thinking=False,
                confirm="yes",
            )

        self.assertEqual(result["text"], "generated text")
        self.assertFalse(result["thinking_enabled"])
        self.assertEqual(
            self.tokenizer.chat_template_options,
            (
                messages,
                {
                    "tokenize": False,
                    "add_generation_prompt": True,
                    "enable_thinking": False,
                },
            ),
        )

    def test_llama_requires_model_version_and_adult_license_review(self):
        with patch.object(hf, "hf_transformers_infer") as infer:
            with self.assertRaisesRegex(PermissionError, "parent/guardian"):
                hf.llama_models_chat(
                    "cached/llama",
                    "llama4",
                    prompt="hello",
                )
            with self.assertRaisesRegex(ValueError, "model_version"):
                hf.llama_models_chat(
                    "cached/llama",
                    "unknown",
                    prompt="hello",
                    authorized_adult_confirmed=True,
                )
        infer.assert_not_called()

    def test_llama_chat_reuses_local_only_transformers_adapter(self):
        response = {"model_id": "cached/llama", "text": "answer"}
        with patch.object(
            hf, "hf_transformers_infer", return_value=response
        ) as infer:
            result = hf.llama_models_chat(
                "cached/llama",
                "llama3.1",
                prompt="hello",
                authorized_adult_confirmed=True,
                confirm="yes",
            )

        self.assertEqual(result, response)
        infer.assert_called_once_with(
            model_id="cached/llama",
            messages=[{"role": "user", "content": "hello"}],
            task="text-generation",
            max_new_tokens=128,
            device="auto",
            confirm="yes",
        )

    def test_rejects_urls_and_unbounded_generation_options(self):
        with patch.object(hf, "_load_backend", return_value=self.backend):
            with self.assertRaisesRegex(ValueError, "not a URL"):
                hf.hf_transformers_infer("https://example/model", "hello")
            with self.assertRaisesRegex(ValueError, "between 1"):
                hf.hf_transformers_infer(
                    "cached/model", "hello", max_new_tokens=513
                )

    def test_clear_cache_releases_loaded_model(self):
        with patch.object(hf, "_load_backend", return_value=self.backend):
            hf.hf_transformers_infer("cached/model", "hello", confirm="yes")
        self.assertEqual(hf.hf_transformers_clear_cache(), {"models_cleared": 1})
        self.assertEqual(hf.hf_transformers_clear_cache(), {"models_cleared": 0})


if __name__ == "__main__":
    unittest.main()
