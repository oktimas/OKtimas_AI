"""Higress integration for OKTIMAS.

Higress (unverified) [237] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/higress-group/higress

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HIGRESS_URL',)
_HIGRESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HIGRESS_ENDPOINT = _val
        break
_HIGRESS_AVAILABLE = bool(_HIGRESS_ENDPOINT)
_HIGRESS_IMPORT_ERROR = None if _HIGRESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Higress adapter"
)


_logger = logging.getLogger("oktimas.higress")


def is_higress_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HIGRESS_AVAILABLE


def higress_memory_add(text: str, namespace: str = "higress") -> str:
    """Store a note in the OKTIMAS memory layer under the Higress namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def higress_memory_search(query: str, namespace: str = "higress", k: int = 3) -> list:
    """Search OKTIMAS memory for Higress notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def higress_get_info() -> dict:
    """Return Higress integration info for discovery/registry."""
    return {
        "name": "Higress",
        "repo": "https://github.com/higress-group/higress",
        "license": "unverified",
        "kind": "adapter",
        "available": _HIGRESS_AVAILABLE,
        "load_error": _HIGRESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_higress_available",
            "higress_memory_add",
            "higress_memory_search",
        ],
    }


__all__ = [
    "is_higress_available",
    "higress_memory_add",
    "higress_memory_search",
    "higress_get_info",
]

if _HIGRESS_AVAILABLE:
    _logger.info("Higress adapter configured")
else:
    _logger.debug("Higress adapter not configured")
