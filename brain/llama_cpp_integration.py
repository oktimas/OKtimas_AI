"""llama.cpp integration for OKTIMAS.

Provides select llama.cpp capabilities integrated into the OKTIMAS framework.
llama.cpp is a C/C++ backend for LLM inference.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging
from importlib.util import find_spec
from typing import Any, Mapping

from brain.local_llm_http import (
    LocalLLMHTTPError,
    request_json,
    validate_loopback_base_url,
)

try:
    _LLAMA_CPP_AVAILABLE = find_spec("llama_cpp") is not None
except (ImportError, ValueError):
    _LLAMA_CPP_AVAILABLE = False

_logger = logging.getLogger("oktimas.llama_cpp")
_DEFAULT_BASE_URL = "http://localhost:8080"


class LlamaCppIntegrationError(RuntimeError):
    """An explicit llama-server request or response failure."""


def _api_request(method: str, path: str, base_url: str,
                 timeout: float, payload: dict | None = None):
    try:
        return request_json(method, path, base_url, timeout, payload)
    except LocalLLMHTTPError as exc:
        raise LlamaCppIntegrationError(str(exc)) from exc


def _mapping(value: Any) -> Mapping[str, Any]:
    if isinstance(value, Mapping):
        return value
    raise LlamaCppIntegrationError(
        "llama-server returned an unsupported JSON response shape.")


def _prepare_generation(model: str, prompt: str,
                        max_tokens: int) -> tuple[str, str, int]:
    model = str(model or "").strip()
    prompt = str(prompt or "").strip()
    if not model or not prompt:
        raise LlamaCppIntegrationError("Both model and prompt/message are required.")
    try:
        limit = int(max_tokens)
    except (TypeError, ValueError) as exc:
        raise LlamaCppIntegrationError(
            "max_tokens must be an integer from 1 to 8192.") from exc
    if not 1 <= limit <= 8192:
        raise LlamaCppIntegrationError("max_tokens must be from 1 to 8192.")
    return model, prompt, limit


def is_llama_cpp_available() -> bool:
    """Return whether the optional Python bindings are installed."""
    return _LLAMA_CPP_AVAILABLE


def llama_cpp_get_info() -> dict:
    """Return package and local-server discovery information."""
    return {
        "name": "llama.cpp",
        "repo": "https://github.com/ggml-org/llama.cpp",
        "url": "https://github.com/ggml-org/llama.cpp",
        "available": _LLAMA_CPP_AVAILABLE,
        "python_package_available": _LLAMA_CPP_AVAILABLE,
        "license": "MIT",
        "runtime": _DEFAULT_BASE_URL,
        "capabilities": [
            "llama_cpp_runtime_status",
            "llama_cpp_list_models",
            "llama_cpp_chat",
            "llama_cpp_complete",
        ],
    }


def llama_cpp_runtime_status(base_url: str = _DEFAULT_BASE_URL,
                             timeout: float = 10.0) -> dict:
    """Check the local llama-server and list models it serves."""
    response = _api_request("GET", "/v1/models", base_url, timeout)
    models = response.get("data")
    if not isinstance(models, list):
        raise LlamaCppIntegrationError(
            "llama-server /v1/models response omitted its data list.")
    model_ids = []
    for model in models:
        item = _mapping(model)
        if item.get("id"):
            model_ids.append(str(item["id"]))
    return {"available": True,
            "base_url": validate_loopback_base_url(base_url),
            "models": model_ids, "model_count": len(model_ids)}


def llama_cpp_list_models(base_url: str = _DEFAULT_BASE_URL,
                          timeout: float = 10.0) -> dict:
    """List model IDs served by the local llama-server."""
    response = _api_request("GET", "/v1/models", base_url, timeout)
    models = response.get("data")
    if not isinstance(models, list):
        raise LlamaCppIntegrationError(
            "llama-server /v1/models response omitted its data list.")
    for model in models:
        _mapping(model)
    return {"models": models}


def llama_cpp_chat(model: str, message: str, system: str = "",
                   base_url: str = _DEFAULT_BASE_URL,
                   timeout: float = 60.0, max_tokens: int = 512) -> dict:
    """Run one OpenAI-compatible chat-completion request locally."""
    model, message, limit = _prepare_generation(model, message, max_tokens)
    messages = []
    if system:
        messages.append({"role": "system", "content": str(system)})
    messages.append({"role": "user", "content": message})
    response = _api_request(
        "POST", "/v1/chat/completions", base_url, timeout,
        {"model": model, "messages": messages, "max_tokens": limit,
         "stream": False})
    choices = response.get("choices")
    if not isinstance(choices, list) or not choices:
        raise LlamaCppIntegrationError(
            "llama-server chat response omitted its choices.")
    choice = _mapping(choices[0])
    message_data = _mapping(choice.get("message"))
    if "content" not in message_data:
        raise LlamaCppIntegrationError(
            "llama-server chat response omitted message content.")
    return {"model": response.get("model", model),
            "response": message_data["content"],
            "finish_reason": choice.get("finish_reason"),
            "usage": response.get("usage")}


def llama_cpp_complete(model: str, prompt: str,
                       base_url: str = _DEFAULT_BASE_URL,
                       timeout: float = 60.0, max_tokens: int = 512) -> dict:
    """Run one OpenAI-compatible text-completion request locally."""
    model, prompt, limit = _prepare_generation(model, prompt, max_tokens)
    response = _api_request(
        "POST", "/v1/completions", base_url, timeout,
        {"model": model, "prompt": prompt, "max_tokens": limit,
         "stream": False})
    choices = response.get("choices")
    if not isinstance(choices, list) or not choices:
        raise LlamaCppIntegrationError(
            "llama-server completion response omitted its choices.")
    choice = _mapping(choices[0])
    if "text" not in choice:
        raise LlamaCppIntegrationError(
            "llama-server completion response omitted its text.")
    return {"model": response.get("model", model),
            "response": choice["text"],
            "finish_reason": choice.get("finish_reason"),
            "usage": response.get("usage")}


def llama_cpp_generate(prompt: str, model: str = "default",
                       base_url: str = _DEFAULT_BASE_URL,
                       timeout: float = 60.0, max_tokens: int = 512) -> str:
    """Compatibility helper returning the generated text."""
    return llama_cpp_complete(model, prompt, base_url, timeout,
                              max_tokens)["response"]


def llama_cpp_memory_add(text: str, namespace: str = "llama_cpp") -> str:
    """Store text in OKTIMAS memory without requiring native llama.cpp bindings."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llama_cpp_memory_search(
    query: str, namespace: str = "llama_cpp", k: int = 3
) -> list:
    """Search OKTIMAS memory using the llama.cpp namespace."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "LlamaCppIntegrationError",
    "is_llama_cpp_available",
    "llama_cpp_get_info",
    "llama_cpp_runtime_status",
    "llama_cpp_list_models",
    "llama_cpp_chat",
    "llama_cpp_complete",
    "llama_cpp_memory_add",
    "llama_cpp_memory_search",
    "llama_cpp_generate",
]

if _LLAMA_CPP_AVAILABLE:
    _logger.info("llama.cpp integration loaded successfully")
else:
    _logger.debug("llama.cpp not available - integration will be no-op")
