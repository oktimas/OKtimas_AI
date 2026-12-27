"""Wealthfolio integration for OKTIMAS.

Wealthfolio (unverified) [581] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wealthfolio/wealthfolio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_WEALTHFOLIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WEALTHFOLIO_ENDPOINT = _val
        break
_WEALTHFOLIO_AVAILABLE = bool(_WEALTHFOLIO_ENDPOINT)
_WEALTHFOLIO_IMPORT_ERROR = None if _WEALTHFOLIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Wealthfolio adapter"
)


_logger = logging.getLogger("oktimas.wealthfolio")


def is_wealthfolio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WEALTHFOLIO_AVAILABLE


def wealthfolio_memory_add(text: str, namespace: str = "wealthfolio") -> str:
    """Store a note in the OKTIMAS memory layer under the Wealthfolio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wealthfolio_memory_search(query: str, namespace: str = "wealthfolio", k: int = 3) -> list:
    """Search OKTIMAS memory for Wealthfolio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wealthfolio_get_info() -> dict:
    """Return Wealthfolio integration info for discovery/registry."""
    return {
        "name": "Wealthfolio",
        "repo": "https://github.com/wealthfolio/wealthfolio",
        "license": "unverified",
        "kind": "adapter",
        "available": _WEALTHFOLIO_AVAILABLE,
        "load_error": _WEALTHFOLIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wealthfolio_available",
            "wealthfolio_memory_add",
            "wealthfolio_memory_search",
        ],
    }


__all__ = [
    "is_wealthfolio_available",
    "wealthfolio_memory_add",
    "wealthfolio_memory_search",
    "wealthfolio_get_info",
]

if _WEALTHFOLIO_AVAILABLE:
    _logger.info("Wealthfolio adapter configured")
else:
    _logger.debug("Wealthfolio adapter not configured")
