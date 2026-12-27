"""Qwen2.5-Omni integration for OKTIMAS.

Qwen2.5-Omni (unverified) [80] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/QwenLM/Qwen2.5-Omni

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QWEN2_5_OMNI_URL',)
_QWEN2_5_OMNI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QWEN2_5_OMNI_ENDPOINT = _val
        break
_QWEN2_5_OMNI_AVAILABLE = bool(_QWEN2_5_OMNI_ENDPOINT)
_QWEN2_5_OMNI_IMPORT_ERROR = None if _QWEN2_5_OMNI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Qwen2.5-Omni adapter"
)


_logger = logging.getLogger("oktimas.qwen2_5_omni")


def is_qwen2_5_omni_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QWEN2_5_OMNI_AVAILABLE


def qwen2_5_omni_memory_add(text: str, namespace: str = "qwen2_5_omni") -> str:
    """Store a note in the OKTIMAS memory layer under the Qwen2.5-Omni namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qwen2_5_omni_memory_search(query: str, namespace: str = "qwen2_5_omni", k: int = 3) -> list:
    """Search OKTIMAS memory for Qwen2.5-Omni notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qwen2_5_omni_get_info() -> dict:
    """Return Qwen2.5-Omni integration info for discovery/registry."""
    return {
        "name": "Qwen2.5-Omni",
        "repo": "https://github.com/QwenLM/Qwen2.5-Omni",
        "license": "unverified",
        "kind": "adapter",
        "available": _QWEN2_5_OMNI_AVAILABLE,
        "load_error": _QWEN2_5_OMNI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qwen2_5_omni_available",
            "qwen2_5_omni_memory_add",
            "qwen2_5_omni_memory_search",
        ],
    }


__all__ = [
    "is_qwen2_5_omni_available",
    "qwen2_5_omni_memory_add",
    "qwen2_5_omni_memory_search",
    "qwen2_5_omni_get_info",
]

if _QWEN2_5_OMNI_AVAILABLE:
    _logger.info("Qwen2.5-Omni adapter configured")
else:
    _logger.debug("Qwen2.5-Omni adapter not configured")
