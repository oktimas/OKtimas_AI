# FIXED

# Proceed with the rest of the file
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
    _VLLM_AVAILABLE = find_spec("vllm") is not None
except (ImportError, ValueError):
    _VLLM_AVAILABLE = False


_logger = logging.getLogger("oktimas.vllm")


class VLLMIntegrationError(RuntimeError):
    """An explicit local-runtime or API response failure."""


def _validate_local_base_url(base_url: str) -> str:
    try:
        return validate_loopback_base_url(base_url)
    except LocalLLMHTTPError as exc:
        raise VLLMIntegrationError(str(exc)) from exc


def _mapping(value: Any) -> Mapping[str, Any]:
    if isinstance(value, Mapping):
        return value
    raise VLLMIntegrationError("vLLM returned an unsupported JSON response shape.")


def _local_api_request(method: str, path: str, base_url: str,
                       timeout: float, payload: dict | None = None):
    try:
        return request_json(method, path, base_url, timeout, payload)
    except LocalLLMHTTPError as exc:
        raise VLLMIntegrationError(str(exc)) from exc


def is_vllm_available() -> bool:
    """Check if vLLM is available in the current environment."""
    return _VLLM_AVAILABLE


def vllm_get_info() -> dict:
    """Return vLLM integration info for discovery/registry."""
    return {
        "name": "vLLM",
        "repo": "https://github.com/vllm-project/vllm",
        "url": "https://github.com/vllm-project/vllm",
        "license": "Apache-2.0",
        "available": _VLLM_AVAILABLE,
        "python_package_available": _VLLM_AVAILABLE,
        "runtime": "OpenAI-compatible local API at http://localhost:8000",
        "capabilities": [
            "is_vllm_available",
            "vllm_runtime_status",
            "vllm_list_models",
            "vllm_chat",
            "vllm_generate",
            "vllm_memory_add",
            "vllm_memory_search",
        ],
    }


def vllm_runtime_status(base_url: str = "http://localhost:8000",
                        timeout: float = 10.0) -> dict:
    """Check the local OpenAI-compatible API and its served models."""
    response = _local_api_request("GET", "/v1/models", base_url, timeout)
    models = response.get("data")
    if not isinstance(models, list):
        raise VLLMIntegrationError("vLLM /v1/models response omitted its data list.")
    model_ids = []
    for model in models:
        item = _mapping(model)
        if item.get("id"):
            model_ids.append(str(item["id"]))
    return {"available": True, "base_url": _validate_local_base_url(base_url),
            "models": model_ids, "model_count": len(model_ids)}


def vllm_list_models(base_url: str = "http://localhost:8000",
                     timeout: float = 10.0) -> dict:
    """List model IDs served by the local vLLM API."""
    response = _local_api_request("GET", "/v1/models", base_url, timeout)
    models = response.get("data")
    if not isinstance(models, list):
        raise VLLMIntegrationError("vLLM /v1/models response omitted its data list.")
    for model in models:
        _mapping(model)
    return {"models": models}


def _validate_generation(model: str, text: str, max_tokens: int) -> tuple[str, str, int]:
    model = str(model or "").strip()
    text = str(text or "").strip()
    if not model or not text:
        raise VLLMIntegrationError("Both model and prompt/message are required.")
    try:
        limit = int(max_tokens)
    except (TypeError, ValueError) as exc:
        raise VLLMIntegrationError("max_tokens must be an integer from 1 to 8192.") from exc
    if not 1 <= limit <= 8192:
        raise VLLMIntegrationError("max_tokens must be from 1 to 8192.")
    return model, text, limit


def vllm_chat(model: str, message: str, system: str = "",
              base_url: str = "http://localhost:8000",
              timeout: float = 60.0, max_tokens: int = 512) -> dict:
    """Call the local OpenAI-compatible chat-completions endpoint."""
    model, message, limit = _validate_generation(model, message, max_tokens)
    messages = []
    if system:
        messages.append({"role": "system", "content": str(system)})
    messages.append({"role": "user", "content": message})
    response = _local_api_request(
        "POST", "/v1/chat/completions", base_url, timeout,
        {"model": model, "messages": messages, "max_tokens": limit,
         "stream": False})
    choices = response.get("choices")
    if not isinstance(choices, list) or not choices:
        raise VLLMIntegrationError("vLLM chat response omitted its choices.")
    choice = _mapping(choices[0])
    message_data = _mapping(choice.get("message"))
    if "content" not in message_data:
        raise VLLMIntegrationError("vLLM chat response omitted message content.")
    return {"model": response.get("model", model),
            "response": message_data["content"],
            "finish_reason": choice.get("finish_reason"),
            "usage": response.get("usage")}


def vllm_generate(model: str, prompt: str,
                  base_url: str = "http://localhost:8000",
                  timeout: float = 60.0, max_tokens: int = 512) -> dict:
    """Call the local OpenAI-compatible completions endpoint."""
    model, prompt, limit = _validate_generation(model, prompt, max_tokens)
    response = _local_api_request(
        "POST", "/v1/completions", base_url, timeout,
        {"model": model, "prompt": prompt, "max_tokens": limit,
         "stream": False})
    choices = response.get("choices")
    if not isinstance(choices, list) or not choices:
        raise VLLMIntegrationError("vLLM completion response omitted its choices.")
    choice = _mapping(choices[0])
    if "text" not in choice:
        raise VLLMIntegrationError("vLLM completion response omitted its text.")
    return {"model": response.get("model", model),
            "response": choice["text"],
            "finish_reason": choice.get("finish_reason"),
            "usage": response.get("usage")}


def vllm_memory_add(text: str, namespace: str = "vllm") -> str:
    """Add memory using vLLM format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vllm_memory_search(query: str, namespace: str = "vllm", k: int = 3) -> list:
    """Search memory using vLLM query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


# Export key symbols for easy importing
__all__ = [
    "VLLMIntegrationError",
    "is_vllm_available",
    "vllm_get_info",
    "vllm_runtime_status",
    "vllm_list_models",
    "vllm_chat",
    "vllm_generate",
    "vllm_memory_add",
    "vllm_memory_search",
]

# Log integration status
if _VLLM_AVAILABLE:
    _logger.info("vLLM integration loaded successfully")
else:
    _logger.debug("vLLM not available - integration will be no-op")
# END
