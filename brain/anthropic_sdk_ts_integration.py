"""Anthropic SDK TypeScript integration for OKTIMAS.

Anthropic SDK TypeScript (MIT) [B101] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anthropics/anthropic-sdk-typescript

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANTHROPIC_TS_DIR',)
_ANTHROPIC_SDK_TS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANTHROPIC_SDK_TS_ENDPOINT = _val
        break
_ANTHROPIC_SDK_TS_AVAILABLE = bool(_ANTHROPIC_SDK_TS_ENDPOINT)
_ANTHROPIC_SDK_TS_IMPORT_ERROR = None if _ANTHROPIC_SDK_TS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Anthropic SDK TypeScript adapter"
)


_logger = logging.getLogger("oktimas.anthropic_sdk_ts")


def is_anthropic_sdk_ts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANTHROPIC_SDK_TS_AVAILABLE


def anthropic_sdk_ts_memory_add(text: str, namespace: str = "anthropic_sdk_ts") -> str:
    """Store a note in the OKTIMAS memory layer under the Anthropic SDK TypeScript namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anthropic_sdk_ts_memory_search(query: str, namespace: str = "anthropic_sdk_ts", k: int = 3) -> list:
    """Search OKTIMAS memory for Anthropic SDK TypeScript notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anthropic_sdk_ts_get_info() -> dict:
    """Return Anthropic SDK TypeScript integration info for discovery/registry."""
    return {
        "name": "Anthropic SDK TypeScript",
        "repo": "https://github.com/anthropics/anthropic-sdk-typescript",
        "license": "MIT",
        "kind": "adapter",
        "available": _ANTHROPIC_SDK_TS_AVAILABLE,
        "load_error": _ANTHROPIC_SDK_TS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_anthropic_sdk_ts_available",
            "anthropic_sdk_ts_memory_add",
            "anthropic_sdk_ts_memory_search",
        ],
    }


__all__ = [
    "is_anthropic_sdk_ts_available",
    "anthropic_sdk_ts_memory_add",
    "anthropic_sdk_ts_memory_search",
    "anthropic_sdk_ts_get_info",
]

if _ANTHROPIC_SDK_TS_AVAILABLE:
    _logger.info("Anthropic SDK TypeScript adapter configured")
else:
    _logger.debug("Anthropic SDK TypeScript adapter not configured")
