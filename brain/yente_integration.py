"""Yente integration for OKTIMAS.

Sanctions screening search API.
https://github.com/opensanctions/yente

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YENTE_BASE_URL',)
_YENTE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YENTE_ENDPOINT = _val
        break
_YENTE_AVAILABLE = bool(_YENTE_ENDPOINT)
_YENTE_IMPORT_ERROR = None if _YENTE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Yente adapter"
)


_logger = logging.getLogger("oktimas.yente")


def is_yente_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YENTE_AVAILABLE


def yente_memory_add(text: str, namespace: str = "yente") -> str:
    """Store a note in the OKTIMAS memory layer under the Yente namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yente_memory_search(query: str, namespace: str = "yente", k: int = 3) -> list:
    """Search OKTIMAS memory for Yente notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yente_get_info() -> dict:
    """Return Yente integration info for discovery/registry."""
    return {
        "name": "Yente",
        "repo": "https://github.com/opensanctions/yente",
        "license": "MIT",
        "kind": "adapter",
        "available": _YENTE_AVAILABLE,
        "load_error": _YENTE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yente_available",
            "yente_memory_add",
            "yente_memory_search",
        ],
    }


__all__ = [
    "is_yente_available",
    "yente_memory_add",
    "yente_memory_search",
    "yente_get_info",
]

if _YENTE_AVAILABLE:
    _logger.info("Yente adapter configured")
else:
    _logger.debug("Yente adapter not configured")
