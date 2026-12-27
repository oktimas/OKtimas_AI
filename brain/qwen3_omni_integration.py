"""Qwen3-Omni integration for OKTIMAS.

Qwen3-Omni (unverified) [81] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/QwenLM/Qwen3-Omni

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QWEN3_OMNI_URL',)
_QWEN3_OMNI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QWEN3_OMNI_ENDPOINT = _val
        break
_QWEN3_OMNI_AVAILABLE = bool(_QWEN3_OMNI_ENDPOINT)
_QWEN3_OMNI_IMPORT_ERROR = None if _QWEN3_OMNI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Qwen3-Omni adapter"
)


_logger = logging.getLogger("oktimas.qwen3_omni")


def is_qwen3_omni_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QWEN3_OMNI_AVAILABLE


def qwen3_omni_memory_add(text: str, namespace: str = "qwen3_omni") -> str:
    """Store a note in the OKTIMAS memory layer under the Qwen3-Omni namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qwen3_omni_memory_search(query: str, namespace: str = "qwen3_omni", k: int = 3) -> list:
    """Search OKTIMAS memory for Qwen3-Omni notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qwen3_omni_get_info() -> dict:
    """Return Qwen3-Omni integration info for discovery/registry."""
    return {
        "name": "Qwen3-Omni",
        "repo": "https://github.com/QwenLM/Qwen3-Omni",
        "license": "unverified",
        "kind": "adapter",
        "available": _QWEN3_OMNI_AVAILABLE,
        "load_error": _QWEN3_OMNI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qwen3_omni_available",
            "qwen3_omni_memory_add",
            "qwen3_omni_memory_search",
        ],
    }


__all__ = [
    "is_qwen3_omni_available",
    "qwen3_omni_memory_add",
    "qwen3_omni_memory_search",
    "qwen3_omni_get_info",
]

if _QWEN3_OMNI_AVAILABLE:
    _logger.info("Qwen3-Omni adapter configured")
else:
    _logger.debug("Qwen3-Omni adapter not configured")
