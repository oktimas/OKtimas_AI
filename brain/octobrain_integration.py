"""Octobrain integration for OKTIMAS.

Octobrain (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Muvon/octobrain

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OCTOBRAIN_URL',)
_OCTOBRAIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OCTOBRAIN_ENDPOINT = _val
        break
_OCTOBRAIN_AVAILABLE = bool(_OCTOBRAIN_ENDPOINT)
_OCTOBRAIN_IMPORT_ERROR = None if _OCTOBRAIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Octobrain adapter"
)


_logger = logging.getLogger("oktimas.octobrain")


def is_octobrain_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OCTOBRAIN_AVAILABLE


def octobrain_memory_add(text: str, namespace: str = "octobrain") -> str:
    """Store a note in the OKTIMAS memory layer under the Octobrain namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def octobrain_memory_search(query: str, namespace: str = "octobrain", k: int = 3) -> list:
    """Search OKTIMAS memory for Octobrain notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def octobrain_get_info() -> dict:
    """Return Octobrain integration info for discovery/registry."""
    return {
        "name": "Octobrain",
        "repo": "https://github.com/Muvon/octobrain",
        "license": "unverified",
        "kind": "adapter",
        "available": _OCTOBRAIN_AVAILABLE,
        "load_error": _OCTOBRAIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_octobrain_available",
            "octobrain_memory_add",
            "octobrain_memory_search",
        ],
    }


__all__ = [
    "is_octobrain_available",
    "octobrain_memory_add",
    "octobrain_memory_search",
    "octobrain_get_info",
]

if _OCTOBRAIN_AVAILABLE:
    _logger.info("Octobrain adapter configured")
else:
    _logger.debug("Octobrain adapter not configured")
