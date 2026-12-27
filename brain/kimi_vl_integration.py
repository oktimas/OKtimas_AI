"""Kimi-VL integration for OKTIMAS.

Kimi-VL (unverified) [102] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MoonshotAI/Kimi-VL

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KIMI_VL_URL',)
_KIMI_VL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KIMI_VL_ENDPOINT = _val
        break
_KIMI_VL_AVAILABLE = bool(_KIMI_VL_ENDPOINT)
_KIMI_VL_IMPORT_ERROR = None if _KIMI_VL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kimi-VL adapter"
)


_logger = logging.getLogger("oktimas.kimi_vl")


def is_kimi_vl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KIMI_VL_AVAILABLE


def kimi_vl_memory_add(text: str, namespace: str = "kimi_vl") -> str:
    """Store a note in the OKTIMAS memory layer under the Kimi-VL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kimi_vl_memory_search(query: str, namespace: str = "kimi_vl", k: int = 3) -> list:
    """Search OKTIMAS memory for Kimi-VL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kimi_vl_get_info() -> dict:
    """Return Kimi-VL integration info for discovery/registry."""
    return {
        "name": "Kimi-VL",
        "repo": "https://github.com/MoonshotAI/Kimi-VL",
        "license": "unverified",
        "kind": "adapter",
        "available": _KIMI_VL_AVAILABLE,
        "load_error": _KIMI_VL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kimi_vl_available",
            "kimi_vl_memory_add",
            "kimi_vl_memory_search",
        ],
    }


__all__ = [
    "is_kimi_vl_available",
    "kimi_vl_memory_add",
    "kimi_vl_memory_search",
    "kimi_vl_get_info",
]

if _KIMI_VL_AVAILABLE:
    _logger.info("Kimi-VL adapter configured")
else:
    _logger.debug("Kimi-VL adapter not configured")
