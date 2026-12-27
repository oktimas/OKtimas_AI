"""Refine integration for OKTIMAS.

Refine (unverified) [1202] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/refinedev/refine

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_REFINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REFINE_ENDPOINT = _val
        break
_REFINE_AVAILABLE = bool(_REFINE_ENDPOINT)
_REFINE_IMPORT_ERROR = None if _REFINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Refine adapter"
)


_logger = logging.getLogger("oktimas.refine")


def is_refine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REFINE_AVAILABLE


def refine_memory_add(text: str, namespace: str = "refine") -> str:
    """Store a note in the OKTIMAS memory layer under the Refine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def refine_memory_search(query: str, namespace: str = "refine", k: int = 3) -> list:
    """Search OKTIMAS memory for Refine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def refine_get_info() -> dict:
    """Return Refine integration info for discovery/registry."""
    return {
        "name": "Refine",
        "repo": "https://github.com/refinedev/refine",
        "license": "unverified",
        "kind": "adapter",
        "available": _REFINE_AVAILABLE,
        "load_error": _REFINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_refine_available",
            "refine_memory_add",
            "refine_memory_search",
        ],
    }


__all__ = [
    "is_refine_available",
    "refine_memory_add",
    "refine_memory_search",
    "refine_get_info",
]

if _REFINE_AVAILABLE:
    _logger.info("Refine adapter configured")
else:
    _logger.debug("Refine adapter not configured")
