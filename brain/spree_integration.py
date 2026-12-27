"""Spree integration for OKTIMAS.

Spree (unverified) [631] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/spree/spree

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SPREE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPREE_ENDPOINT = _val
        break
_SPREE_AVAILABLE = bool(_SPREE_ENDPOINT)
_SPREE_IMPORT_ERROR = None if _SPREE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Spree adapter"
)


_logger = logging.getLogger("oktimas.spree")


def is_spree_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPREE_AVAILABLE


def spree_memory_add(text: str, namespace: str = "spree") -> str:
    """Store a note in the OKTIMAS memory layer under the Spree namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def spree_memory_search(query: str, namespace: str = "spree", k: int = 3) -> list:
    """Search OKTIMAS memory for Spree notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def spree_get_info() -> dict:
    """Return Spree integration info for discovery/registry."""
    return {
        "name": "Spree",
        "repo": "https://github.com/spree/spree",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPREE_AVAILABLE,
        "load_error": _SPREE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_spree_available",
            "spree_memory_add",
            "spree_memory_search",
        ],
    }


__all__ = [
    "is_spree_available",
    "spree_memory_add",
    "spree_memory_search",
    "spree_get_info",
]

if _SPREE_AVAILABLE:
    _logger.info("Spree adapter configured")
else:
    _logger.debug("Spree adapter not configured")
