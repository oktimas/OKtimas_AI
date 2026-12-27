"""Solidus integration for OKTIMAS.

Solidus (unverified) [637] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/solidusio/solidus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SOLIDUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SOLIDUS_ENDPOINT = _val
        break
_SOLIDUS_AVAILABLE = bool(_SOLIDUS_ENDPOINT)
_SOLIDUS_IMPORT_ERROR = None if _SOLIDUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Solidus adapter"
)


_logger = logging.getLogger("oktimas.solidus")


def is_solidus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SOLIDUS_AVAILABLE


def solidus_memory_add(text: str, namespace: str = "solidus") -> str:
    """Store a note in the OKTIMAS memory layer under the Solidus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def solidus_memory_search(query: str, namespace: str = "solidus", k: int = 3) -> list:
    """Search OKTIMAS memory for Solidus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def solidus_get_info() -> dict:
    """Return Solidus integration info for discovery/registry."""
    return {
        "name": "Solidus",
        "repo": "https://github.com/solidusio/solidus",
        "license": "unverified",
        "kind": "adapter",
        "available": _SOLIDUS_AVAILABLE,
        "load_error": _SOLIDUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_solidus_available",
            "solidus_memory_add",
            "solidus_memory_search",
        ],
    }


__all__ = [
    "is_solidus_available",
    "solidus_memory_add",
    "solidus_memory_search",
    "solidus_get_info",
]

if _SOLIDUS_AVAILABLE:
    _logger.info("Solidus adapter configured")
else:
    _logger.debug("Solidus adapter not configured")
