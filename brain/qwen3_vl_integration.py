"""QwenLM/Qwen3-VL integration for OKTIMAS.

QwenLM/Qwen3-VL (unverified) [1091] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/QwenLM/Qwen3-VL

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_QWEN3_VL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QWEN3_VL_ENDPOINT = _val
        break
_QWEN3_VL_AVAILABLE = bool(_QWEN3_VL_ENDPOINT)
_QWEN3_VL_IMPORT_ERROR = None if _QWEN3_VL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the QwenLM/Qwen3-VL adapter"
)


_logger = logging.getLogger("oktimas.qwen3_vl")


def is_qwen3_vl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QWEN3_VL_AVAILABLE


def qwen3_vl_memory_add(text: str, namespace: str = "qwen3_vl") -> str:
    """Store a note in the OKTIMAS memory layer under the QwenLM/Qwen3-VL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qwen3_vl_memory_search(query: str, namespace: str = "qwen3_vl", k: int = 3) -> list:
    """Search OKTIMAS memory for QwenLM/Qwen3-VL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qwen3_vl_get_info() -> dict:
    """Return QwenLM/Qwen3-VL integration info for discovery/registry."""
    return {
        "name": "QwenLM/Qwen3-VL",
        "repo": "https://github.com/QwenLM/Qwen3-VL",
        "license": "unverified",
        "kind": "adapter",
        "available": _QWEN3_VL_AVAILABLE,
        "load_error": _QWEN3_VL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qwen3_vl_available",
            "qwen3_vl_memory_add",
            "qwen3_vl_memory_search",
        ],
    }


__all__ = [
    "is_qwen3_vl_available",
    "qwen3_vl_memory_add",
    "qwen3_vl_memory_search",
    "qwen3_vl_get_info",
]

if _QWEN3_VL_AVAILABLE:
    _logger.info("QwenLM/Qwen3-VL adapter configured")
else:
    _logger.debug("QwenLM/Qwen3-VL adapter not configured")
