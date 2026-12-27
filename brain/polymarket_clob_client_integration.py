"""Polymarket CLOB Client integration for OKTIMAS.

Polymarket CLOB Client (unverified) [492] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Polymarket/py-clob-client

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('POLYMARKET_CLOB_CLIENT_URL',)
_POLYMARKET_CLOB_CLIENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _POLYMARKET_CLOB_CLIENT_ENDPOINT = _val
        break
_POLYMARKET_CLOB_CLIENT_AVAILABLE = bool(_POLYMARKET_CLOB_CLIENT_ENDPOINT)
_POLYMARKET_CLOB_CLIENT_IMPORT_ERROR = None if _POLYMARKET_CLOB_CLIENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Polymarket CLOB Client adapter"
)


_logger = logging.getLogger("oktimas.polymarket_clob_client")


def is_polymarket_clob_client_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _POLYMARKET_CLOB_CLIENT_AVAILABLE


def polymarket_clob_client_memory_add(text: str, namespace: str = "polymarket_clob_client") -> str:
    """Store a note in the OKTIMAS memory layer under the Polymarket CLOB Client namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def polymarket_clob_client_memory_search(query: str, namespace: str = "polymarket_clob_client", k: int = 3) -> list:
    """Search OKTIMAS memory for Polymarket CLOB Client notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def polymarket_clob_client_get_info() -> dict:
    """Return Polymarket CLOB Client integration info for discovery/registry."""
    return {
        "name": "Polymarket CLOB Client",
        "repo": "https://github.com/Polymarket/py-clob-client",
        "license": "unverified",
        "kind": "adapter",
        "available": _POLYMARKET_CLOB_CLIENT_AVAILABLE,
        "load_error": _POLYMARKET_CLOB_CLIENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_polymarket_clob_client_available",
            "polymarket_clob_client_memory_add",
            "polymarket_clob_client_memory_search",
        ],
    }


__all__ = [
    "is_polymarket_clob_client_available",
    "polymarket_clob_client_memory_add",
    "polymarket_clob_client_memory_search",
    "polymarket_clob_client_get_info",
]

if _POLYMARKET_CLOB_CLIENT_AVAILABLE:
    _logger.info("Polymarket CLOB Client adapter configured")
else:
    _logger.debug("Polymarket CLOB Client adapter not configured")
