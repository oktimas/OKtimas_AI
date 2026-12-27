"""Deltares/XBeach integration for OKTIMAS.

Deltares/XBeach (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Deltares/XBeach

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DELTARES_XBEACH_URL',)
_DELTARES_XBEACH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DELTARES_XBEACH_ENDPOINT = _val
        break
_DELTARES_XBEACH_AVAILABLE = bool(_DELTARES_XBEACH_ENDPOINT)
_DELTARES_XBEACH_IMPORT_ERROR = None if _DELTARES_XBEACH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Deltares/XBeach adapter"
)


_logger = logging.getLogger("oktimas.deltares_xbeach")


def is_deltares_xbeach_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DELTARES_XBEACH_AVAILABLE


def deltares_xbeach_memory_add(text: str, namespace: str = "deltares_xbeach") -> str:
    """Store a note in the OKTIMAS memory layer under the Deltares/XBeach namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deltares_xbeach_memory_search(query: str, namespace: str = "deltares_xbeach", k: int = 3) -> list:
    """Search OKTIMAS memory for Deltares/XBeach notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deltares_xbeach_get_info() -> dict:
    """Return Deltares/XBeach integration info for discovery/registry."""
    return {
        "name": "Deltares/XBeach",
        "repo": "https://github.com/Deltares/XBeach",
        "license": "unverified",
        "kind": "adapter",
        "available": _DELTARES_XBEACH_AVAILABLE,
        "load_error": _DELTARES_XBEACH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deltares_xbeach_available",
            "deltares_xbeach_memory_add",
            "deltares_xbeach_memory_search",
        ],
    }


__all__ = [
    "is_deltares_xbeach_available",
    "deltares_xbeach_memory_add",
    "deltares_xbeach_memory_search",
    "deltares_xbeach_get_info",
]

if _DELTARES_XBEACH_AVAILABLE:
    _logger.info("Deltares/XBeach adapter configured")
else:
    _logger.debug("Deltares/XBeach adapter not configured")
