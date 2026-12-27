"""Local-only runtime adapter for Hugging Face Transformers.

The existing transformers_layer is a deterministic architecture demo. This
module provides real model inference when the upstream package and local model
weights are available.
"""

from __future__ import annotations

from collections import OrderedDict
from collections.abc import Mapping, Sequence
from contextlib import nullcontext
from importlib import metadata
import math
from threading import RLock
from typing import Any


_UPSTREAM = "https://github.com/huggingface/transformers"
_TASK_MODELS = {
    "text-generation": "AutoModelForCausalLM",
    "text2text-generation": "AutoModelForSeq2SeqLM",
    "text-classification": "AutoModelForSequenceClassification",
}
_MAX_INPUT_CHARS = 32_000
_MAX_INPUT_TOKENS = 4_096
_MAX_NEW_TOKENS = 512
_MODEL_CACHE = OrderedDict()
_CACHE_LOCK = RLock()


def _load_backend():
    try:
        import torch
        import transformers
    except ImportError as exc:
        raise RuntimeError(
            "Hugging Face Transformers and PyTorch must be installed in a compatible environment"
        ) from exc
    return torch, transformers


def hf_transformers_info() -> dict[str, Any]:
    try:
        transformers_version = metadata.version("transformers")
    except metadata.PackageNotFoundError:
        transformers_version = None
    try:
        torch_version = metadata.version("torch")
    except metadata.PackageNotFoundError:
        torch_version = None

    return {
        "name": "Hugging Face Transformers",
        "upstream": _UPSTREAM,
        "license": "Apache-2.0",
        "transformers_installed": transformers_version is not None,
        "transformers_version": transformers_version,
        "torch_installed": torch_version is not None,
        "torch_version": torch_version,
        "tasks": sorted(_TASK_MODELS),
        "loading": "local_files_only; trust_remote_code=False",
        "model_downloads": False,
    }


def _resolve_device(torch, requested: str) -> str:
    if requested not in ("auto", "cpu", "cuda"):
        raise ValueError("device must be auto, cpu, or cuda")
    cuda_available = bool(torch.cuda.is_available())
    if requested == "cuda" and not cuda_available:
        raise RuntimeError("CUDA was requested but is unavailable")
    if requested == "auto":
        return "cuda" if cuda_available else "cpu"
    return requested


def _load_model(torch, transformers, model_id: str, task: str, device: str):
    key = (model_id, task, device)
    if key in _MODEL_CACHE:
        _MODEL_CACHE.move_to_end(key)
        return _MODEL_CACHE[key]

    tokenizer = transformers.AutoTokenizer.from_pretrained(
        model_id,
        local_files_only=True,
        trust_remote_code=False,
    )
    model_class = getattr(transformers, _TASK_MODELS[task])
    model = model_class.from_pretrained(
        model_id,
        local_files_only=True,
        trust_remote_code=False,
    )
    model.to(device)
    model.eval()

    _MODEL_CACHE.clear()
    _MODEL_CACHE[key] = (tokenizer, model, torch)
    return _MODEL_CACHE[key]


def _is_cached(model_id: str, task: str, requested_device: str) -> bool:
    with _CACHE_LOCK:
        return any(
            key[0] == model_id
            and key[1] == task
            and (requested_device == "auto" or key[2] == requested_device)
            for key in _MODEL_CACHE
        )


def hf_transformers_infer(
    model_id: str,
    text: str = "",
    task: str = "text-generation",
    max_new_tokens: int = 128,
    device: str = "auto",
    confirm: str = "",
    messages: Sequence[Mapping[str, Any]] | None = None,
    enable_thinking: bool | None = None,
) -> dict[str, Any]:
    """Run inference using only an already-local model or Hugging Face cache."""
    model_id = str(model_id or "").strip()
    if not model_id or "://" in model_id:
        raise ValueError("model_id must be a local path or cached model identifier, not a URL")
    task = str(task or "").strip().lower()
    if messages is None:
        if not isinstance(text, str) or not text.strip():
            raise ValueError("text must be a non-empty string")
        input_chars = len(text)
    else:
        if task != "text-generation":
            raise ValueError("chat messages are supported only for text-generation")
        if (
            not isinstance(messages, Sequence)
            or isinstance(messages, (str, bytes))
            or not messages
        ):
            raise ValueError("messages must be a non-empty sequence")
        if any(
            not isinstance(message, Mapping)
            or not isinstance(message.get("role"), str)
            or not isinstance(message.get("content"), str)
            for message in messages
        ):
            raise ValueError("each message must contain string role and content fields")
        input_chars = sum(len(message["content"]) for message in messages)
    if input_chars > _MAX_INPUT_CHARS:
        raise ValueError("text exceeds the local inference input limit")
    if enable_thinking is not None and not isinstance(enable_thinking, bool):
        raise ValueError("enable_thinking must be a boolean or None")
    device = str(device or "").strip().lower()
    if device not in ("auto", "cpu", "cuda"):
        raise ValueError("device must be auto, cpu, or cuda")
    if task not in _TASK_MODELS:
        raise ValueError("task must be one of: " + ", ".join(sorted(_TASK_MODELS)))
    if isinstance(max_new_tokens, bool) or not isinstance(max_new_tokens, int):
        raise ValueError("max_new_tokens must be an integer")
    if not 1 <= max_new_tokens <= _MAX_NEW_TOKENS:
        raise ValueError("max_new_tokens must be between 1 and %d" % _MAX_NEW_TOKENS)
    if not _is_cached(model_id, task, device) and str(confirm).strip().lower() not in ("yes", "confirm"):
        raise RuntimeError(
            "Loading local model weights uses system memory; repeat with confirm=yes"
        )

    torch, transformers = _load_backend()
    selected_device = _resolve_device(torch, device)

    with _CACHE_LOCK:
        cache_key = (model_id, task, selected_device)
        if (
            cache_key not in _MODEL_CACHE
            and str(confirm).strip().lower() not in ("yes", "confirm")
        ):
            raise RuntimeError(
                "Loading local model weights uses system memory; repeat with confirm=yes"
            )
        tokenizer, model, torch = _load_model(
            torch, transformers, model_id, task, selected_device
        )

    if messages is not None:
        apply_chat_template = getattr(tokenizer, "apply_chat_template", None)
        if not callable(apply_chat_template):
            raise RuntimeError("the selected tokenizer does not provide a chat template")
        template_options = {
            "tokenize": False,
            "add_generation_prompt": True,
        }
        if enable_thinking is not None:
            template_options["enable_thinking"] = enable_thinking
        text = apply_chat_template([dict(message) for message in messages], **template_options)

    encoded = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=_MAX_INPUT_TOKENS,
    )
    inputs = {
        key: value.to(selected_device) if callable(getattr(value, "to", None)) else value
        for key, value in encoded.items()
    }

    with getattr(torch, "inference_mode", nullcontext)():
        if task in ("text-generation", "text2text-generation"):
            output = model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=False,
            )
            if task == "text-generation":
                prompt_length = inputs["input_ids"].shape[-1]
                output = output[0][prompt_length:]
            else:
                output = output[0]
            result = {
                "model_id": model_id,
                "task": task,
                "device": selected_device,
                "text": tokenizer.decode(output, skip_special_tokens=True),
            }
            if messages is not None and enable_thinking is not None:
                result["thinking_enabled"] = enable_thinking
        else:
            output = model(**inputs)
            logits = output.logits.detach().cpu().tolist()
            scores = logits[0] if logits and isinstance(logits[0], list) else logits
            if not scores:
                raise RuntimeError("model returned no classification scores")
            peak = max(scores)
            exponentials = [math.exp(score - peak) for score in scores]
            total = sum(exponentials)
            probabilities = [value / total for value in exponentials]
            label_id = max(range(len(probabilities)), key=probabilities.__getitem__)
            labels = getattr(model.config, "id2label", {}) or {}
            label = labels.get(label_id, labels.get(str(label_id), str(label_id)))
            result = {
                "model_id": model_id,
                "task": task,
                "device": selected_device,
                "label": label,
                "score": probabilities[label_id],
                "scores": probabilities,
            }

    return result


def hf_transformers_clear_cache() -> dict[str, int]:
    """Release the adapter's cached model and tokenizer references."""
    with _CACHE_LOCK:
        count = len(_MODEL_CACHE)
        _MODEL_CACHE.clear()
    return {"models_cleared": count}


def qwen3_get_info() -> dict[str, Any]:
    return {
        "name": "Qwen3",
        "upstream": "https://github.com/QwenLM/Qwen3",
        "license": "Apache-2.0 for open-weight models; verify the selected model card",
        "runtime": hf_transformers_info(),
        "chat_template": "Qwen3 tokenizer apply_chat_template",
        "model_downloads": False,
    }


def qwen3_chat(
    model_id: str,
    messages: Sequence[Mapping[str, Any]],
    max_new_tokens: int = 128,
    device: str = "auto",
    enable_thinking: bool | None = None,
    confirm: str = "",
) -> dict[str, Any]:
    """Run a Qwen3 chat template with cached local weights only."""
    return hf_transformers_infer(
        model_id=model_id,
        messages=messages,
        task="text-generation",
        max_new_tokens=max_new_tokens,
        device=device,
        enable_thinking=enable_thinking,
        confirm=confirm,
    )


def qwen3_dispatch(
    op: str = "info",
    model_id: str = "",
    messages: Sequence[Mapping[str, Any]] | None = None,
    text: str = "",
    max_new_tokens: int = 128,
    device: str = "auto",
    enable_thinking: bool | None = None,
    confirm: str = "",
):
    operation = str(op or "info").strip().lower()
    if operation in ("info", "status"):
        return qwen3_get_info()
    if operation == "chat":
        if messages is None:
            if not isinstance(text, str) or not text.strip():
                raise ValueError("provide messages or text for a Qwen3 chat")
            messages = [{"role": "user", "content": text}]
        return qwen3_chat(
            model_id=model_id,
            messages=messages,
            max_new_tokens=max_new_tokens,
            device=device,
            enable_thinking=enable_thinking,
            confirm=confirm,
        )
    raise ValueError("Qwen3 operation must be info or chat")


_LLAMA_LICENSE_PATHS = {
    "llama2": "models/llama2/LICENSE",
    "llama3": "models/llama3/LICENSE",
    "llama3.1": "models/llama3_1/LICENSE",
    "llama3.2": "models/llama3_2/LICENSE",
    "llama3.3": "models/llama3_3/LICENSE",
    "llama4": "models/llama4/LICENSE",
}


def llama_models_get_info() -> dict[str, Any]:
    return {
        "name": "Meta Llama Models",
        "upstream": "https://github.com/meta-llama/llama-models",
        "license": "Version-specific Llama Community License; not OSI-style open source",
        "root_license": "README link to model-specific terms; no single model license",
        "versions": {
            version: "https://github.com/meta-llama/llama-models/blob/main/" + path
            for version, path in _LLAMA_LICENSE_PATHS.items()
        },
        "inference_backend": "OKTIMAS local-only Hugging Face Transformers adapter",
        "model_downloads": False,
        "source_or_weights_vendored": False,
        "adult_license_review_required": True,
    }


def llama_models_chat(
    model_id: str,
    model_version: str,
    messages: Sequence[Mapping[str, Any]] | None = None,
    prompt: str = "",
    max_new_tokens: int = 128,
    device: str = "auto",
    authorized_adult_confirmed: bool = False,
    confirm: str = "",
) -> dict[str, Any]:
    """Run an already-authorized local Llama checkpoint; never downloads it."""
    version = str(model_version or "").strip().lower()
    if version not in _LLAMA_LICENSE_PATHS:
        raise ValueError(
            "model_version must identify a version-specific license: "
            + ", ".join(_LLAMA_LICENSE_PATHS)
        )
    if authorized_adult_confirmed is not True:
        raise PermissionError(
            "A parent/guardian or authorized license owner must review and accept the selected model terms"
        )
    if messages is None:
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("provide messages or prompt for Llama inference")
        messages = [{"role": "user", "content": prompt}]
    return hf_transformers_infer(
        model_id=model_id,
        messages=messages,
        task="text-generation",
        max_new_tokens=max_new_tokens,
        device=device,
        confirm=confirm,
    )


def llama_models_dispatch(
    op: str = "info",
    model_id: str = "",
    model_version: str = "",
    messages: Sequence[Mapping[str, Any]] | None = None,
    prompt: str = "",
    max_new_tokens: int = 128,
    device: str = "auto",
    authorized_adult_confirmed: bool = False,
    confirm: str = "",
):
    operation = str(op or "info").strip().lower()
    if operation in ("info", "status", "licenses"):
        return llama_models_get_info()
    if operation == "chat":
        return llama_models_chat(
            model_id=model_id,
            model_version=model_version,
            messages=messages,
            prompt=prompt,
            max_new_tokens=max_new_tokens,
            device=device,
            authorized_adult_confirmed=authorized_adult_confirmed,
            confirm=confirm,
        )
    raise ValueError("llama_models operation must be info, licenses, or chat")
