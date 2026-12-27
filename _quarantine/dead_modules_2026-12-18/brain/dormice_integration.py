"""Dormice integration for OKTIMAS.

Dormice (Apache-2.0) [52] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/BitMiracle-AI/Dormice

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DORMICE_URL',)
_DORMICE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DORMICE_ENDPOINT = _val
        break
_DORMICE_AVAILABLE = bool(_DORMICE_ENDPOINT)
_DORMICE_IMPORT_ERROR = None if _DORMICE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Dormice adapter"
)


_logger = logging.getLogger("oktimas.dormice")


def is_dormice_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DORMICE_AVAILABLE


def dormice_memory_add(text: str, namespace: str = "dormice") -> str:
    """Store a note in the OKTIMAS memory layer under the Dormice namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dormice_memory_search(query: str, namespace: str = "dormice", k: int = 3) -> list:
    """Search OKTIMAS memory for Dormice notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dormice_get_info() -> dict:
    """Return Dormice integration info for discovery/registry."""
    return {
        "name": "Dormice",
        "repo": "https://github.com/BitMiracle-AI/Dormice",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _DORMICE_AVAILABLE,
        "load_error": _DORMICE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dormice_available",
            "dormice_memory_add",
            "dormice_memory_search",
        ],
    }


__all__ = [
    "is_dormice_available",
    "dormice_memory_add",
    "dormice_memory_search",
    "dormice_get_info",
]

if _DORMICE_AVAILABLE:
    _logger.info("Dormice adapter configured")
else:
    _logger.debug("Dormice adapter not configured")
