"""Ghostfolio integration for OKTIMAS.

Ghostfolio (unverified) [580] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ghostfolio/ghostfolio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GHOSTFOLIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GHOSTFOLIO_ENDPOINT = _val
        break
_GHOSTFOLIO_AVAILABLE = bool(_GHOSTFOLIO_ENDPOINT)
_GHOSTFOLIO_IMPORT_ERROR = None if _GHOSTFOLIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Ghostfolio adapter"
)


_logger = logging.getLogger("oktimas.ghostfolio")


def is_ghostfolio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GHOSTFOLIO_AVAILABLE


def ghostfolio_memory_add(text: str, namespace: str = "ghostfolio") -> str:
    """Store a note in the OKTIMAS memory layer under the Ghostfolio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ghostfolio_memory_search(query: str, namespace: str = "ghostfolio", k: int = 3) -> list:
    """Search OKTIMAS memory for Ghostfolio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ghostfolio_get_info() -> dict:
    """Return Ghostfolio integration info for discovery/registry."""
    return {
        "name": "Ghostfolio",
        "repo": "https://github.com/ghostfolio/ghostfolio",
        "license": "unverified",
        "kind": "adapter",
        "available": _GHOSTFOLIO_AVAILABLE,
        "load_error": _GHOSTFOLIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ghostfolio_available",
            "ghostfolio_memory_add",
            "ghostfolio_memory_search",
        ],
    }


__all__ = [
    "is_ghostfolio_available",
    "ghostfolio_memory_add",
    "ghostfolio_memory_search",
    "ghostfolio_get_info",
]

if _GHOSTFOLIO_AVAILABLE:
    _logger.info("Ghostfolio adapter configured")
else:
    _logger.debug("Ghostfolio adapter not configured")
