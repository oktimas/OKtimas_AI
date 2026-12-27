"""Turborepo integration for OKTIMAS.

Turborepo (unverified) [500] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vercel/turborepo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TURBOREPO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TURBOREPO_ENDPOINT = _val
        break
_TURBOREPO_AVAILABLE = bool(_TURBOREPO_ENDPOINT)
_TURBOREPO_IMPORT_ERROR = None if _TURBOREPO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Turborepo adapter"
)


_logger = logging.getLogger("oktimas.turborepo")


def is_turborepo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TURBOREPO_AVAILABLE


def turborepo_memory_add(text: str, namespace: str = "turborepo") -> str:
    """Store a note in the OKTIMAS memory layer under the Turborepo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def turborepo_memory_search(query: str, namespace: str = "turborepo", k: int = 3) -> list:
    """Search OKTIMAS memory for Turborepo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def turborepo_get_info() -> dict:
    """Return Turborepo integration info for discovery/registry."""
    return {
        "name": "Turborepo",
        "repo": "https://github.com/vercel/turborepo",
        "license": "unverified",
        "kind": "adapter",
        "available": _TURBOREPO_AVAILABLE,
        "load_error": _TURBOREPO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_turborepo_available",
            "turborepo_memory_add",
            "turborepo_memory_search",
        ],
    }


__all__ = [
    "is_turborepo_available",
    "turborepo_memory_add",
    "turborepo_memory_search",
    "turborepo_get_info",
]

if _TURBOREPO_AVAILABLE:
    _logger.info("Turborepo adapter configured")
else:
    _logger.debug("Turborepo adapter not configured")
