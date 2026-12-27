"""Vendure integration for OKTIMAS.

Vendure (unverified) [629] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vendurehq/vendure

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_VENDURE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VENDURE_ENDPOINT = _val
        break
_VENDURE_AVAILABLE = bool(_VENDURE_ENDPOINT)
_VENDURE_IMPORT_ERROR = None if _VENDURE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Vendure adapter"
)


_logger = logging.getLogger("oktimas.vendure")


def is_vendure_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VENDURE_AVAILABLE


def vendure_memory_add(text: str, namespace: str = "vendure") -> str:
    """Store a note in the OKTIMAS memory layer under the Vendure namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vendure_memory_search(query: str, namespace: str = "vendure", k: int = 3) -> list:
    """Search OKTIMAS memory for Vendure notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vendure_get_info() -> dict:
    """Return Vendure integration info for discovery/registry."""
    return {
        "name": "Vendure",
        "repo": "https://github.com/vendurehq/vendure",
        "license": "unverified",
        "kind": "adapter",
        "available": _VENDURE_AVAILABLE,
        "load_error": _VENDURE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vendure_available",
            "vendure_memory_add",
            "vendure_memory_search",
        ],
    }


__all__ = [
    "is_vendure_available",
    "vendure_memory_add",
    "vendure_memory_search",
    "vendure_get_info",
]

if _VENDURE_AVAILABLE:
    _logger.info("Vendure adapter configured")
else:
    _logger.debug("Vendure adapter not configured")
