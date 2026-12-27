"""Local-only adapter for the archived Mistral Inference runtime."""

from __future__ import annotations

from importlib import metadata
from pathlib import Path
from threading import RLock
from typing import Any


_UPSTREAM = "https://github.com/mistralai/mistral-inference"
_MODEL_CACHE: dict[str, tuple[Any, Any, Any]] = {}
_CACHE_LOCK = RLock()
_MAX_PROMPT_CHARS = 32_000
_MAX_NEW_TOKENS = 1_024


def _load_backend():
    try:
        from mistral_common.protocol.instruct.messages import UserMessage
        from mistral_common.protocol.instruct.request import ChatCompletionRequest
        from mistral_common.tokens.tokenizers.mistral import MistralTokenizer
        from mistral_inference.generate import generate
        from mistral_inference.transformer import Transformer
    except ImportError as exc:
        raise RuntimeError(
            "Install mistral-inference and its compatible GPU dependencies "
            "in a supported environment before using local inference."
        ) from exc
    return MistralTokenizer, Transformer, generate, ChatCompletionRequest, UserMessage


def mistral_inference_get_info() -> dict[str, Any]:
    try:
        version = metadata.version("mistral-inference")
        installed = True
    except metadata.PackageNotFoundError:
        version = None
        installed = False
    return {
        "name": "Mistral Inference",
        "upstream": _UPSTREAM,
        "license": "Apache-2.0",
        "archived": True,
        "installed": installed,
        "version": version,
        "runtime": "local model folder; no download or hosted API",
        "model_downloads": False,
        "model_license_note": (
            "Model weights have model-specific terms; verify the selected "
            "checkpoint's license separately."
        ),
        "load_confirmation_required": True,
    }


def mistral_inference_chat(
    model_dir: str,
    prompt: str,
    tokenizer_file: str = "",
    max_new_tokens: int = 256,
    confirm_load: str = "",
    model_license_confirmed: bool = False,
) -> dict[str, Any]:
    """Run deterministic local chat against an already-present Mistral checkpoint."""
    prompt = str(prompt or "")
    if not prompt.strip():
        raise ValueError("prompt must be a non-empty string")
    if len(prompt) > _MAX_PROMPT_CHARS:
        raise ValueError("prompt exceeds the local inference input limit")
    if isinstance(max_new_tokens, bool) or not isinstance(max_new_tokens, int):
        raise ValueError("max_new_tokens must be an integer")
    if not 1 <= max_new_tokens <= _MAX_NEW_TOKENS:
        raise ValueError(f"max_new_tokens must be between 1 and {_MAX_NEW_TOKENS}")
    if model_license_confirmed is not True:
        raise PermissionError(
            "Review the selected checkpoint's model license and repeat with "
            "model_license_confirmed=True"
        )

    model_dir = str(model_dir or "").strip()
    if not model_dir:
        raise ValueError("model_dir must be a non-empty local directory path")
    model_path = Path(model_dir).expanduser().resolve()
    if not model_path.is_dir():
        raise ValueError("model_dir must be an existing local directory")
    tokenizer_path = Path(str(tokenizer_file or model_path / "tekken.json"))
    if not tokenizer_path.is_absolute():
        tokenizer_path = model_path / tokenizer_path
    tokenizer_path = tokenizer_path.resolve()
    if not tokenizer_path.is_file() or not tokenizer_path.is_relative_to(model_path):
        raise ValueError("tokenizer_file must be an existing file inside model_dir")

    cache_key = str(model_path)
    with _CACHE_LOCK:
        cached = _MODEL_CACHE.get(cache_key)
        if cached is None:
            if str(confirm_load or "").strip().casefold() not in ("yes", "confirm"):
                raise RuntimeError(
                    "Loading local Mistral weights uses system memory; repeat with confirm_load=yes"
                )
            MistralTokenizer, Transformer, generate, ChatCompletionRequest, UserMessage = (
                _load_backend()
            )
            tokenizer = MistralTokenizer.from_file(str(tokenizer_path))
            model = Transformer.from_folder(str(model_path))
            cached = (tokenizer, model, generate, ChatCompletionRequest, UserMessage)
            _MODEL_CACHE.clear()
            _MODEL_CACHE[cache_key] = cached

        tokenizer, model, generate, ChatCompletionRequest, UserMessage = cached
        request = ChatCompletionRequest(messages=[UserMessage(content=prompt)])
        tokens = tokenizer.encode_chat_completion(request).tokens
        eos_id = tokenizer.instruct_tokenizer.tokenizer.eos_id
        output_tokens, _ = generate(
            [tokens],
            model,
            max_tokens=max_new_tokens,
            temperature=0.0,
            eos_id=eos_id,
        )
        response = tokenizer.instruct_tokenizer.tokenizer.decode(output_tokens[0])

    return {
        "model_dir": str(model_path),
        "response": str(response),
        "max_new_tokens": max_new_tokens,
        "runtime": "mistral-inference",
        "network_used": False,
    }


def mistral_inference_clear_cache() -> dict[str, int]:
    with _CACHE_LOCK:
        count = len(_MODEL_CACHE)
        _MODEL_CACHE.clear()
    return {"models_cleared": count}


__all__ = [
    "mistral_inference_get_info",
    "mistral_inference_chat",
    "mistral_inference_clear_cache",
]
