"""nuclear integration for OKTIMAS.

nuclear (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nukeop/nuclear

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NUCLEAR_URL',)
_NUCLEAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NUCLEAR_ENDPOINT = _val
        break
_NUCLEAR_AVAILABLE = bool(_NUCLEAR_ENDPOINT)
_NUCLEAR_IMPORT_ERROR = None if _NUCLEAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nuclear adapter"
)


_logger = logging.getLogger("oktimas.nuclear")


def is_nuclear_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NUCLEAR_AVAILABLE


def nuclear_memory_add(text: str, namespace: str = "nuclear") -> str:
    """Store a note in the OKTIMAS memory layer under the nuclear namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nuclear_memory_search(query: str, namespace: str = "nuclear", k: int = 3) -> list:
    """Search OKTIMAS memory for nuclear notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nuclear_get_info() -> dict:
    """Return nuclear integration info for discovery/registry."""
    return {
        "name": "nuclear",
        "repo": "https://github.com/nukeop/nuclear",
        "license": "unverified",
        "kind": "adapter",
        "available": _NUCLEAR_AVAILABLE,
        "load_error": _NUCLEAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nuclear_available",
            "nuclear_memory_add",
            "nuclear_memory_search",
        ],
    }


__all__ = [
    "is_nuclear_available",
    "nuclear_memory_add",
    "nuclear_memory_search",
    "nuclear_get_info",
]

if _NUCLEAR_AVAILABLE:
    _logger.info("nuclear adapter configured")
else:
    _logger.debug("nuclear adapter not configured")
