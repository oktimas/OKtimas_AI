"""Ollama integration for OKTIMAS.

Provides select Ollama capabilities integrated into the OKTIMAS framework.
Ollama is a local LLM runtime for running Llama and other models locally.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/ollama/ollama
"""

from __future__ import annotations

import logging
from typing import Any, Mapping
from urllib.parse import urlparse

ollama = None
_OLLAMA_IMPORT_ERROR = None

try:
    import ollama
except Exception as exc:
    _OLLAMA_IMPORT_ERROR = exc

_logger = logging.getLogger("oktimas.ollama")
_LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


class OllamaIntegrationError(RuntimeError):
    """An explicit local-runtime or client configuration failure."""


def _validate_local_host(host: str) -> str:
    parsed = urlparse(str(host or ""))
    if (parsed.scheme != "http" or parsed.hostname not in _LOCAL_HOSTS
            or parsed.username or parsed.password or parsed.path not in ("", "/")
            or parsed.query or parsed.fragment):
        raise OllamaIntegrationError(
            "Ollama host must be a plain HTTP loopback URL "
            "(localhost, 127.0.0.1, or ::1).")
    return str(host).rstrip("/")


def _mapping(value: Any) -> Mapping[str, Any]:
    if isinstance(value, Mapping):
        return value
    model_dump = getattr(value, "model_dump", None)
    if callable(model_dump):
        result = model_dump()
        if isinstance(result, Mapping):
            return result
    to_dict = getattr(value, "dict", None)
    if callable(to_dict):
        result = to_dict()
        if isinstance(result, Mapping):
            return result
    raise OllamaIntegrationError("Ollama returned an unsupported response shape.")


def is_ollama_available() -> bool:
    """Return whether the optional Python client can be imported."""
    return ollama is not None


def ollama_get_info() -> dict:
    """Return Ollama integration info for discovery/registry."""
    return {
        "name": "Ollama",
        "repo": "https://github.com/ollama/ollama",
        "license": "MIT",
        "available": is_ollama_available(),
        "runtime": "local Ollama server at http://localhost:11434",
        "capabilities": [
            "is_ollama_available",
            "create_ollama_client",
            "ollama_runtime_status",
            "ollama_list_models",
            "ollama_chat",
            "ollama_generate",
            "ollama_memory_add",
            "ollama_memory_search",
        ],
    }


def create_ollama_client(host: str = "http://localhost:11434",
                         timeout: float = 30.0):
    """Create a client limited to a local Ollama endpoint."""
    host = _validate_local_host(host)
    if not 0 < float(timeout) <= 300:
        raise OllamaIntegrationError("timeout must be greater than 0 and at most 300 seconds.")
    if ollama is None:
        raise OllamaIntegrationError(
            "The optional 'ollama' Python client is unavailable; install the "
            "project's pinned Ollama dependency.") from _OLLAMA_IMPORT_ERROR
    try:
        client = ollama.Client(host=host, timeout=float(timeout))
        return {
            "client": client,
            "mode": "local_llm",
            "config": {"host": host, "timeout": float(timeout)},
            "status": "client_ready",
        }
    except Exception as exc:
        raise OllamaIntegrationError(
            "Could not create the Ollama client: %s" % exc) from exc


def _runtime_call(operation: str, host: str, timeout: float, **kwargs):
    try:
        client = create_ollama_client(host=host, timeout=timeout)["client"]
        method = getattr(client, operation)
        return method(**kwargs)
    except OllamaIntegrationError:
        raise
    except Exception as exc:
        raise OllamaIntegrationError(
            "Ollama %s failed: %s" % (operation, exc)) from exc


def ollama_runtime_status(host: str = "http://localhost:11434",
                          timeout: float = 30.0) -> dict:
    """Check the local runtime and report its installed model names."""
    response = _mapping(_runtime_call("list", host, timeout))
    models = response.get("models", [])
    if not isinstance(models, list):
        raise OllamaIntegrationError("Ollama returned an invalid models list.")
    names = []
    for model in models:
        item = _mapping(model)
        name = item.get("model") or item.get("name")
        if name:
            names.append(str(name))
    return {"available": True, "host": _validate_local_host(host),
            "models": names, "model_count": len(names)}


def ollama_list_models(host: str = "http://localhost:11434",
                       timeout: float = 30.0) -> dict:
    """Return metadata for models already installed in the local runtime."""
    response = _mapping(_runtime_call("list", host, timeout))
    models = response.get("models", [])
    if not isinstance(models, list):
        raise OllamaIntegrationError("Ollama returned an invalid models list.")
    return {"models": [_mapping(model) for model in models]}


def ollama_chat(model: str, message: str, system: str = "",
                host: str = "http://localhost:11434",
                timeout: float = 30.0) -> dict:
    """Run a chat turn on an already-installed local model."""
    model = str(model or "").strip()
    message = str(message or "").strip()
    if not model or not message:
        raise OllamaIntegrationError("Both model and message are required.")
    messages = []
    if system:
        messages.append({"role": "system", "content": str(system)})
    messages.append({"role": "user", "content": message})
    response = _mapping(_runtime_call(
        "chat", host, timeout, model=model, messages=messages))
    if "message" not in response:
        raise OllamaIntegrationError("Ollama chat response omitted its message.")
    message_data = _mapping(response["message"])
    if "content" not in message_data:
        raise OllamaIntegrationError("Ollama chat response omitted message content.")
    return {"model": response.get("model", model),
            "response": str(message_data.get("content", "")),
            "done": response.get("done"),
            "prompt_eval_count": response.get("prompt_eval_count"),
            "eval_count": response.get("eval_count")}


def ollama_generate(model: str, prompt: str, system: str = "",
                    host: str = "http://localhost:11434",
                    timeout: float = 30.0) -> dict:
    """Run a completion on an already-installed local model."""
    model = str(model or "").strip()
    prompt = str(prompt or "").strip()
    if not model or not prompt:
        raise OllamaIntegrationError("Both model and prompt are required.")
    response = _mapping(_runtime_call(
        "generate", host, timeout, model=model, prompt=prompt, system=system))
    if "response" not in response:
        raise OllamaIntegrationError("Ollama generate response omitted its text.")
    return {"model": response.get("model", model),
            "response": str(response.get("response", "")),
            "done": response.get("done"),
            "prompt_eval_count": response.get("prompt_eval_count"),
            "eval_count": response.get("eval_count")}


def ollama_memory_add(text: str, namespace: str = "ollama") -> str:
    """Add memory using Ollama format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ollama_memory_search(query: str, namespace: str = "ollama", k: int = 3) -> list:
    """Search memory using Ollama query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "OllamaIntegrationError",
    "is_ollama_available",
    "ollama_get_info",
    "create_ollama_client",
    "ollama_runtime_status",
    "ollama_list_models",
    "ollama_chat",
    "ollama_generate",
    "ollama_memory_add",
    "ollama_memory_search",
]

if is_ollama_available():
    _logger.info("Ollama integration loaded successfully")
else:
    _logger.debug("Ollama Python client is not installed")
