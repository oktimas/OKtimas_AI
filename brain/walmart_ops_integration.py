"""Walmart Ops integration for OKTIMAS.

Walmart Ops (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/walmart/walmart-operations-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WALMART_OPS_URL',)
_WALMART_OPS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WALMART_OPS_ENDPOINT = _val
        break
_WALMART_OPS_AVAILABLE = bool(_WALMART_OPS_ENDPOINT)
_WALMART_OPS_IMPORT_ERROR = None if _WALMART_OPS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Walmart Ops adapter"
)


_logger = logging.getLogger("oktimas.walmart_ops")


def is_walmart_ops_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WALMART_OPS_AVAILABLE


def walmart_ops_memory_add(text: str, namespace: str = "walmart_ops") -> str:
    """Store a note in the OKTIMAS memory layer under the Walmart Ops namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def walmart_ops_memory_search(query: str, namespace: str = "walmart_ops", k: int = 3) -> list:
    """Search OKTIMAS memory for Walmart Ops notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def walmart_ops_get_info() -> dict:
    """Return Walmart Ops integration info for discovery/registry."""
    return {
        "name": "Walmart Ops",
        "repo": "https://github.com/walmart/walmart-operations-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _WALMART_OPS_AVAILABLE,
        "load_error": _WALMART_OPS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_walmart_ops_available",
            "walmart_ops_memory_add",
            "walmart_ops_memory_search",
        ],
    }


__all__ = [
    "is_walmart_ops_available",
    "walmart_ops_memory_add",
    "walmart_ops_memory_search",
    "walmart_ops_get_info",
]

if _WALMART_OPS_AVAILABLE:
    _logger.info("Walmart Ops adapter configured")
else:
    _logger.debug("Walmart Ops adapter not configured")
