"""rjarry/aerc integration for OKTIMAS.

rjarry/aerc (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rjarry/aerc

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RJARRY_AERC_URL',)
_RJARRY_AERC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RJARRY_AERC_ENDPOINT = _val
        break
_RJARRY_AERC_AVAILABLE = bool(_RJARRY_AERC_ENDPOINT)
_RJARRY_AERC_IMPORT_ERROR = None if _RJARRY_AERC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rjarry/aerc adapter"
)


_logger = logging.getLogger("oktimas.rjarry_aerc")


def is_rjarry_aerc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RJARRY_AERC_AVAILABLE


def rjarry_aerc_memory_add(text: str, namespace: str = "rjarry_aerc") -> str:
    """Store a note in the OKTIMAS memory layer under the rjarry/aerc namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rjarry_aerc_memory_search(query: str, namespace: str = "rjarry_aerc", k: int = 3) -> list:
    """Search OKTIMAS memory for rjarry/aerc notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rjarry_aerc_get_info() -> dict:
    """Return rjarry/aerc integration info for discovery/registry."""
    return {
        "name": "rjarry/aerc",
        "repo": "https://github.com/rjarry/aerc",
        "license": "unverified",
        "kind": "adapter",
        "available": _RJARRY_AERC_AVAILABLE,
        "load_error": _RJARRY_AERC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rjarry_aerc_available",
            "rjarry_aerc_memory_add",
            "rjarry_aerc_memory_search",
        ],
    }


__all__ = [
    "is_rjarry_aerc_available",
    "rjarry_aerc_memory_add",
    "rjarry_aerc_memory_search",
    "rjarry_aerc_get_info",
]

if _RJARRY_AERC_AVAILABLE:
    _logger.info("rjarry/aerc adapter configured")
else:
    _logger.debug("rjarry/aerc adapter not configured")
