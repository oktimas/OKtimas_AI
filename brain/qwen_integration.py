"""Qwen integration for OKTIMAS.

Qwen (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/QwenLM/Qwen

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QWEN_URL',)
_QWEN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QWEN_ENDPOINT = _val
        break
_QWEN_AVAILABLE = bool(_QWEN_ENDPOINT)
_QWEN_IMPORT_ERROR = None if _QWEN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Qwen adapter"
)


_logger = logging.getLogger("oktimas.qwen")


def is_qwen_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QWEN_AVAILABLE


def qwen_memory_add(text: str, namespace: str = "qwen") -> str:
    """Store a note in the OKTIMAS memory layer under the Qwen namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qwen_memory_search(query: str, namespace: str = "qwen", k: int = 3) -> list:
    """Search OKTIMAS memory for Qwen notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qwen_get_info() -> dict:
    """Return Qwen integration info for discovery/registry."""
    return {
        "name": "Qwen",
        "repo": "https://github.com/QwenLM/Qwen",
        "license": "unverified",
        "kind": "adapter",
        "available": _QWEN_AVAILABLE,
        "load_error": _QWEN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qwen_available",
            "qwen_memory_add",
            "qwen_memory_search",
        ],
    }


__all__ = [
    "is_qwen_available",
    "qwen_memory_add",
    "qwen_memory_search",
    "qwen_get_info",
]

if _QWEN_AVAILABLE:
    _logger.info("Qwen adapter configured")
else:
    _logger.debug("Qwen adapter not configured")
