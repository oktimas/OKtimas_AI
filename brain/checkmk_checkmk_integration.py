"""Checkmk/checkmk integration for OKTIMAS.

Checkmk/checkmk (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Checkmk/checkmk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHECKMK_CHECKMK_URL',)
_CHECKMK_CHECKMK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHECKMK_CHECKMK_ENDPOINT = _val
        break
_CHECKMK_CHECKMK_AVAILABLE = bool(_CHECKMK_CHECKMK_ENDPOINT)
_CHECKMK_CHECKMK_IMPORT_ERROR = None if _CHECKMK_CHECKMK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Checkmk/checkmk adapter"
)


_logger = logging.getLogger("oktimas.checkmk_checkmk")


def is_checkmk_checkmk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHECKMK_CHECKMK_AVAILABLE


def checkmk_checkmk_memory_add(text: str, namespace: str = "checkmk_checkmk") -> str:
    """Store a note in the OKTIMAS memory layer under the Checkmk/checkmk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def checkmk_checkmk_memory_search(query: str, namespace: str = "checkmk_checkmk", k: int = 3) -> list:
    """Search OKTIMAS memory for Checkmk/checkmk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def checkmk_checkmk_get_info() -> dict:
    """Return Checkmk/checkmk integration info for discovery/registry."""
    return {
        "name": "Checkmk/checkmk",
        "repo": "https://github.com/Checkmk/checkmk",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHECKMK_CHECKMK_AVAILABLE,
        "load_error": _CHECKMK_CHECKMK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_checkmk_checkmk_available",
            "checkmk_checkmk_memory_add",
            "checkmk_checkmk_memory_search",
        ],
    }


__all__ = [
    "is_checkmk_checkmk_available",
    "checkmk_checkmk_memory_add",
    "checkmk_checkmk_memory_search",
    "checkmk_checkmk_get_info",
]

if _CHECKMK_CHECKMK_AVAILABLE:
    _logger.info("Checkmk/checkmk adapter configured")
else:
    _logger.debug("Checkmk/checkmk adapter not configured")
