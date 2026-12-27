"""Doccano integration for OKTIMAS.

Doccano (MIT) [B338] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/doccano/doccano

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DOCCANO_URL',)
_DOCCANO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOCCANO_ENDPOINT = _val
        break
_DOCCANO_AVAILABLE = bool(_DOCCANO_ENDPOINT)
_DOCCANO_IMPORT_ERROR = None if _DOCCANO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Doccano adapter"
)


_logger = logging.getLogger("oktimas.doccano")


def is_doccano_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOCCANO_AVAILABLE


def doccano_memory_add(text: str, namespace: str = "doccano") -> str:
    """Store a note in the OKTIMAS memory layer under the Doccano namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def doccano_memory_search(query: str, namespace: str = "doccano", k: int = 3) -> list:
    """Search OKTIMAS memory for Doccano notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def doccano_get_info() -> dict:
    """Return Doccano integration info for discovery/registry."""
    return {
        "name": "Doccano",
        "repo": "https://github.com/doccano/doccano",
        "license": "MIT",
        "kind": "adapter",
        "available": _DOCCANO_AVAILABLE,
        "load_error": _DOCCANO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_doccano_available",
            "doccano_memory_add",
            "doccano_memory_search",
        ],
    }


__all__ = [
    "is_doccano_available",
    "doccano_memory_add",
    "doccano_memory_search",
    "doccano_get_info",
]

if _DOCCANO_AVAILABLE:
    _logger.info("Doccano adapter configured")
else:
    _logger.debug("Doccano adapter not configured")
