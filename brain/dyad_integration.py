"""Dyad integration for OKTIMAS.

Dyad (unverified) [463] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dyad-sh/dyad

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DYAD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DYAD_ENDPOINT = _val
        break
_DYAD_AVAILABLE = bool(_DYAD_ENDPOINT)
_DYAD_IMPORT_ERROR = None if _DYAD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Dyad adapter"
)


_logger = logging.getLogger("oktimas.dyad")


def is_dyad_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DYAD_AVAILABLE


def dyad_memory_add(text: str, namespace: str = "dyad") -> str:
    """Store a note in the OKTIMAS memory layer under the Dyad namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dyad_memory_search(query: str, namespace: str = "dyad", k: int = 3) -> list:
    """Search OKTIMAS memory for Dyad notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dyad_get_info() -> dict:
    """Return Dyad integration info for discovery/registry."""
    return {
        "name": "Dyad",
        "repo": "https://github.com/dyad-sh/dyad",
        "license": "unverified",
        "kind": "adapter",
        "available": _DYAD_AVAILABLE,
        "load_error": _DYAD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dyad_available",
            "dyad_memory_add",
            "dyad_memory_search",
        ],
    }


__all__ = [
    "is_dyad_available",
    "dyad_memory_add",
    "dyad_memory_search",
    "dyad_get_info",
]

if _DYAD_AVAILABLE:
    _logger.info("Dyad adapter configured")
else:
    _logger.debug("Dyad adapter not configured")
