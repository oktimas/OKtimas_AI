"""Nebula integration for OKTIMAS.

Nebula (unverified) [269] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vesoft-inc/nebula

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEBULA_URL',)
_NEBULA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEBULA_ENDPOINT = _val
        break
_NEBULA_AVAILABLE = bool(_NEBULA_ENDPOINT)
_NEBULA_IMPORT_ERROR = None if _NEBULA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Nebula adapter"
)


_logger = logging.getLogger("oktimas.nebula")


def is_nebula_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEBULA_AVAILABLE


def nebula_memory_add(text: str, namespace: str = "nebula") -> str:
    """Store a note in the OKTIMAS memory layer under the Nebula namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nebula_memory_search(query: str, namespace: str = "nebula", k: int = 3) -> list:
    """Search OKTIMAS memory for Nebula notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nebula_get_info() -> dict:
    """Return Nebula integration info for discovery/registry."""
    return {
        "name": "Nebula",
        "repo": "https://github.com/vesoft-inc/nebula",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEBULA_AVAILABLE,
        "load_error": _NEBULA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nebula_available",
            "nebula_memory_add",
            "nebula_memory_search",
        ],
    }


__all__ = [
    "is_nebula_available",
    "nebula_memory_add",
    "nebula_memory_search",
    "nebula_get_info",
]

if _NEBULA_AVAILABLE:
    _logger.info("Nebula adapter configured")
else:
    _logger.debug("Nebula adapter not configured")
