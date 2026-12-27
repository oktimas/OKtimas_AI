"""Qwen2-VL integration for OKTIMAS.

Qwen2-VL (unverified) [78] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/QwenLM/Qwen3-VL

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QWEN2_VL_URL',)
_QWEN2_VL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QWEN2_VL_ENDPOINT = _val
        break
_QWEN2_VL_AVAILABLE = bool(_QWEN2_VL_ENDPOINT)
_QWEN2_VL_IMPORT_ERROR = None if _QWEN2_VL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Qwen2-VL adapter"
)


_logger = logging.getLogger("oktimas.qwen2_vl")


def is_qwen2_vl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QWEN2_VL_AVAILABLE


def qwen2_vl_memory_add(text: str, namespace: str = "qwen2_vl") -> str:
    """Store a note in the OKTIMAS memory layer under the Qwen2-VL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qwen2_vl_memory_search(query: str, namespace: str = "qwen2_vl", k: int = 3) -> list:
    """Search OKTIMAS memory for Qwen2-VL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qwen2_vl_get_info() -> dict:
    """Return Qwen2-VL integration info for discovery/registry."""
    return {
        "name": "Qwen2-VL",
        "repo": "https://github.com/QwenLM/Qwen3-VL",
        "license": "unverified",
        "kind": "adapter",
        "available": _QWEN2_VL_AVAILABLE,
        "load_error": _QWEN2_VL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qwen2_vl_available",
            "qwen2_vl_memory_add",
            "qwen2_vl_memory_search",
        ],
    }


__all__ = [
    "is_qwen2_vl_available",
    "qwen2_vl_memory_add",
    "qwen2_vl_memory_search",
    "qwen2_vl_get_info",
]

if _QWEN2_VL_AVAILABLE:
    _logger.info("Qwen2-VL adapter configured")
else:
    _logger.debug("Qwen2-VL adapter not configured")
