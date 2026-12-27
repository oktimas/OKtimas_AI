"""Voyager integration for OKTIMAS.

Voyager (MIT) [54] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MineDojo/Voyager

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VOYAGER_H_URL',)
_VOYAGER_H_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VOYAGER_H_ENDPOINT = _val
        break
_VOYAGER_H_AVAILABLE = bool(_VOYAGER_H_ENDPOINT)
_VOYAGER_H_IMPORT_ERROR = None if _VOYAGER_H_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Voyager adapter"
)


_logger = logging.getLogger("oktimas.voyager_h")


def is_voyager_h_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VOYAGER_H_AVAILABLE


def voyager_h_memory_add(text: str, namespace: str = "voyager_h") -> str:
    """Store a note in the OKTIMAS memory layer under the Voyager namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def voyager_h_memory_search(query: str, namespace: str = "voyager_h", k: int = 3) -> list:
    """Search OKTIMAS memory for Voyager notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def voyager_h_get_info() -> dict:
    """Return Voyager integration info for discovery/registry."""
    return {
        "name": "Voyager",
        "repo": "https://github.com/MineDojo/Voyager",
        "license": "MIT",
        "kind": "adapter",
        "available": _VOYAGER_H_AVAILABLE,
        "load_error": _VOYAGER_H_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_voyager_h_available",
            "voyager_h_memory_add",
            "voyager_h_memory_search",
        ],
    }


__all__ = [
    "is_voyager_h_available",
    "voyager_h_memory_add",
    "voyager_h_memory_search",
    "voyager_h_get_info",
]

if _VOYAGER_H_AVAILABLE:
    _logger.info("Voyager adapter configured")
else:
    _logger.debug("Voyager adapter not configured")
