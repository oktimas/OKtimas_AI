"""osmedeus integration for OKTIMAS.

osmedeus (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/j3ssie/osmedeus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OSMEDEUS_URL',)
_OSMEDEUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OSMEDEUS_ENDPOINT = _val
        break
_OSMEDEUS_AVAILABLE = bool(_OSMEDEUS_ENDPOINT)
_OSMEDEUS_IMPORT_ERROR = None if _OSMEDEUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the osmedeus adapter"
)


_logger = logging.getLogger("oktimas.osmedeus")


def is_osmedeus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OSMEDEUS_AVAILABLE


def osmedeus_memory_add(text: str, namespace: str = "osmedeus") -> str:
    """Store a note in the OKTIMAS memory layer under the osmedeus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def osmedeus_memory_search(query: str, namespace: str = "osmedeus", k: int = 3) -> list:
    """Search OKTIMAS memory for osmedeus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def osmedeus_get_info() -> dict:
    """Return osmedeus integration info for discovery/registry."""
    return {
        "name": "osmedeus",
        "repo": "https://github.com/j3ssie/osmedeus",
        "license": "unverified",
        "kind": "adapter",
        "available": _OSMEDEUS_AVAILABLE,
        "load_error": _OSMEDEUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_osmedeus_available",
            "osmedeus_memory_add",
            "osmedeus_memory_search",
        ],
    }


__all__ = [
    "is_osmedeus_available",
    "osmedeus_memory_add",
    "osmedeus_memory_search",
    "osmedeus_get_info",
]

if _OSMEDEUS_AVAILABLE:
    _logger.info("osmedeus adapter configured")
else:
    _logger.debug("osmedeus adapter not configured")
