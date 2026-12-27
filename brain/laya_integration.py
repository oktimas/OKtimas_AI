"""Laya integration for OKTIMAS.

Laya (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nandhakishorm/laya

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LAYA_URL',)
_LAYA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LAYA_ENDPOINT = _val
        break
_LAYA_AVAILABLE = bool(_LAYA_ENDPOINT)
_LAYA_IMPORT_ERROR = None if _LAYA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Laya adapter"
)


_logger = logging.getLogger("oktimas.laya")


def is_laya_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LAYA_AVAILABLE


def laya_memory_add(text: str, namespace: str = "laya") -> str:
    """Store a note in the OKTIMAS memory layer under the Laya namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def laya_memory_search(query: str, namespace: str = "laya", k: int = 3) -> list:
    """Search OKTIMAS memory for Laya notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def laya_get_info() -> dict:
    """Return Laya integration info for discovery/registry."""
    return {
        "name": "Laya",
        "repo": "https://github.com/nandhakishorm/laya",
        "license": "unverified",
        "kind": "adapter",
        "available": _LAYA_AVAILABLE,
        "load_error": _LAYA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_laya_available",
            "laya_memory_add",
            "laya_memory_search",
        ],
    }


__all__ = [
    "is_laya_available",
    "laya_memory_add",
    "laya_memory_search",
    "laya_get_info",
]

if _LAYA_AVAILABLE:
    _logger.info("Laya adapter configured")
else:
    _logger.debug("Laya adapter not configured")
