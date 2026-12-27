"""LiteLLM integration for OKTIMAS.

Provides select LiteLLM capabilities integrated into the OKTIMAS framework.
LiteLLM is a unified SDK for calling LLM providers.

License: MIT core + enterprise exclusions
Original: https://github.com/BerriAI/litellm
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from functools import partial
import logging

try:
    import litellm as _litellm
except Exception as exc:
    _litellm = None
    _LITELLM_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"
else:
    _LITELLM_IMPORT_ERROR = None

_logger = logging.getLogger("oktimas.litellm")
_LITELLM_AVAILABLE = _litellm is not None


def is_litellm_available() -> bool:
    """Check if LiteLLM is available in the current environment."""
    return _LITELLM_AVAILABLE


def _require_litellm():
    if _litellm is None:
        detail = f" Import failed: {_LITELLM_IMPORT_ERROR}" if _LITELLM_IMPORT_ERROR else ""
        raise RuntimeError(
            "LiteLLM is not installed or failed to import; install the "
            "project's declared dependencies first."
            + detail
        ) from None
    return _litellm


def _validate_provider_options(options):
    sensitive_markers = ("api_key", "secret", "password", "credential", "authorization", "access_key")
    for option in options:
        normalized = option.lower().replace("-", "_")
        if (
            any(marker in normalized for marker in sensitive_markers)
            or normalized == "token"
            or normalized.endswith("_token")
        ):
            raise ValueError(
                "Provider credentials must be configured through environment or secret management, not arguments"
            )


def create_litellm_client(model_name: str | None = None, **kwargs):
    """Create a configured, lazy callable; no provider request is made here."""
    client = _require_litellm()
    options = dict(kwargs)
    _validate_provider_options(options)
    if model_name is not None:
        if not isinstance(model_name, str) or not model_name.strip():
            raise ValueError("model_name must be a non-empty string when provided")
        options["model"] = model_name.strip()
    return partial(client.completion, **options)


def litellm_chat(
    messages: Sequence[Mapping[str, object]],
    model: str,
    **kwargs,
) -> dict:
    """Send a non-streaming chat completion through the configured LiteLLM provider."""
    client = _require_litellm()
    if not isinstance(model, str) or not model.strip():
        raise ValueError("model must be a non-empty LiteLLM model name")
    if not isinstance(messages, Sequence) or isinstance(messages, (str, bytes)) or not messages:
        raise ValueError("messages must be a non-empty sequence of message mappings")
    if any(not isinstance(message, Mapping) for message in messages):
        raise ValueError("each message must be a mapping")
    if kwargs.get("stream"):
        raise ValueError("streaming is not supported by the registry chat operation")
    _validate_provider_options(kwargs)

    response = client.completion(
        model=model.strip(),
        messages=[dict(message) for message in messages],
        **kwargs,
    )
    if isinstance(response, Mapping):
        return dict(response)
    model_dump = getattr(response, "model_dump", None)
    if callable(model_dump):
        return model_dump(exclude_none=True)
    response_dict = getattr(response, "dict", None)
    if callable(response_dict):
        return response_dict(exclude_none=True)
    raise TypeError("LiteLLM returned an unsupported non-streaming response type")


def litellm_tool_dispatch(
    op: str,
    text: str = "",
    query: str = "",
    namespace: str = "",
    k: int = 3,
    model: str | None = None,
    messages: Sequence[Mapping[str, object]] | None = None,
    **kwargs,
):
    """Extra operation handler used by the shared OKTIMAS integration dispatcher."""
    if str(op or "").strip().lower() not in ("chat", "completion", "complete"):
        return "Unsupported LiteLLM operation; use info, add, search, or chat."
    allow_network = kwargs.pop("allow_network", False)
    kwargs.pop("confirm", None)
    allowed = allow_network is True or str(allow_network).strip().lower() == "true"
    if not allowed:
        return {
            "ok": False,
            "error": "external LiteLLM provider call blocked; set allow_network=true only after explicit approval + privacy/cost review",
            "external_network_attempted": False,
        }
    if messages is None:
        if not text:
            raise ValueError("provide messages or text for a LiteLLM chat request")
        messages = [{"role": "user", "content": text}]
    if model is None:
        raise ValueError("model is required for a LiteLLM chat request")
    return litellm_chat(messages=messages, model=model, **kwargs)


def litellm_memory_add(text: str, namespace: str = "litellm") -> str:
    """Add memory using LiteLLM format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def litellm_memory_search(query: str, namespace: str = "litellm", k: int = 3) -> list:
    """Search memory using LiteLLM query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def litellm_get_info() -> dict:
    """Return LiteLLM integration info for discovery/registry."""
    return {
        "name": "LiteLLM",
        "repo": "https://github.com/BerriAI/litellm",
        "license": "MIT",
        "enterprise_exclusions": "litellm/enterprise/ has separate enterprise licensing; no enterprise code is vendored",
        "available": _LITELLM_AVAILABLE,
        "load_error": _LITELLM_IMPORT_ERROR,
        "capabilities": [
            "is_litellm_available",
            "create_litellm_client",
            "litellm_chat",
            "chat",
            "completion",
            "litellm_memory_add",
            "litellm_memory_search",
        ],
    }


# Export key symbols for easy importing
__all__ = [
    "is_litellm_available",
    "litellm_get_info",
    "create_litellm_client",
    "litellm_chat",
    "litellm_tool_dispatch",
    "litellm_memory_add",
    "litellm_memory_search",
]

if _LITELLM_AVAILABLE:
    _logger.info("LiteLLM integration loaded successfully")
