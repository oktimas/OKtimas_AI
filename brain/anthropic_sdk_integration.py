"""Anthropic SDK (Python) integration for OKTIMAS.

Provides direct access to the official Anthropic Python SDK: Claude messages,
tool use, streaming and prompt caching.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/anthropics/anthropic-sdk-python
"""

from __future__ import annotations

import logging
import os

# Anthropic SDK - only usable if installed
_ANTHROPIC_SDK_AVAILABLE = False

try:
    import anthropic  # noqa: F401
    _ANTHROPIC_SDK_AVAILABLE = True
except Exception:
    _ANTHROPIC_SDK_AVAILABLE = False

_logger = logging.getLogger("oktimas.anthropic_sdk")

_MODELS = [
    "claude-sonnet-4-5", "claude-opus-4-1", "claude-haiku-4-5",
]


def is_anthropic_sdk_available() -> bool:
    """Check if the anthropic SDK is importable."""
    return _ANTHROPIC_SDK_AVAILABLE


def anthropic_sdk_get_info() -> dict:
    """Return Anthropic SDK integration info (never exposes the API key)."""
    return {
        "name": "Anthropic SDK (Python)",
        "url": "https://github.com/anthropics/anthropic-sdk-python",
        "license": "MIT",
        "available": _ANTHROPIC_SDK_AVAILABLE,
        "models": list(_MODELS),
        "api_key_configured": bool(os.getenv("ANTHROPIC_API_KEY")),
        "functions": [
            "is_anthropic_sdk_available",
            "anthropic_sdk_get_info",
            "anthropic_sdk_create_client",
            "anthropic_sdk_memory_add",
            "anthropic_sdk_memory_search",
        ],
    }


def anthropic_sdk_create_client(api_key: str | None = None):
    """Create an Anthropic client. Returns None if SDK or key is missing."""
    if not _ANTHROPIC_SDK_AVAILABLE:
        return None
    key = api_key or os.getenv("ANTHROPIC_API_KEY", "")
    if not key:
        return None
    try:
        return anthropic.Anthropic(api_key=key)
    except Exception as e:
        _logger.error("client creation failed: %s", e)
        return None


def anthropic_sdk_memory_add(text: str, namespace: str = "anthropic_sdk") -> str:
    """Store a note in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anthropic_sdk_memory_search(query: str, namespace: str = "anthropic_sdk",
                                k: int = 3) -> list:
    """Search notes via the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_anthropic_sdk_available",
    "anthropic_sdk_get_info",
    "anthropic_sdk_create_client",
    "anthropic_sdk_memory_add",
    "anthropic_sdk_memory_search",
]

if _ANTHROPIC_SDK_AVAILABLE:
    _logger.info("Anthropic SDK integration loaded successfully")
else:
    _logger.debug("anthropic SDK not installed - integration is no-op")