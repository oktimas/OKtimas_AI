"""Amica integration for OKTIMAS.

Amica (unverified) [218] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/semperai/amica

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AMICA_URL',)
_AMICA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AMICA_ENDPOINT = _val
        break
_AMICA_AVAILABLE = bool(_AMICA_ENDPOINT)
_AMICA_IMPORT_ERROR = None if _AMICA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Amica adapter"
)


_logger = logging.getLogger("oktimas.amica")


def is_amica_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AMICA_AVAILABLE


def amica_memory_add(text: str, namespace: str = "amica") -> str:
    """Store a note in the OKTIMAS memory layer under the Amica namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def amica_memory_search(query: str, namespace: str = "amica", k: int = 3) -> list:
    """Search OKTIMAS memory for Amica notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def amica_get_info() -> dict:
    """Return Amica integration info for discovery/registry."""
    return {
        "name": "Amica",
        "repo": "https://github.com/semperai/amica",
        "license": "unverified",
        "kind": "adapter",
        "available": _AMICA_AVAILABLE,
        "load_error": _AMICA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_amica_available",
            "amica_memory_add",
            "amica_memory_search",
        ],
    }


__all__ = [
    "is_amica_available",
    "amica_memory_add",
    "amica_memory_search",
    "amica_get_info",
]

if _AMICA_AVAILABLE:
    _logger.info("Amica adapter configured")
else:
    _logger.debug("Amica adapter not configured")
