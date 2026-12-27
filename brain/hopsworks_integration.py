"""Hopsworks integration for OKTIMAS.

Hopsworks (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/logicalclocks/hopsworks

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HOPSWORKS_URL',)
_HOPSWORKS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HOPSWORKS_ENDPOINT = _val
        break
_HOPSWORKS_AVAILABLE = bool(_HOPSWORKS_ENDPOINT)
_HOPSWORKS_IMPORT_ERROR = None if _HOPSWORKS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Hopsworks adapter"
)


_logger = logging.getLogger("oktimas.hopsworks")


def is_hopsworks_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HOPSWORKS_AVAILABLE


def hopsworks_memory_add(text: str, namespace: str = "hopsworks") -> str:
    """Store a note in the OKTIMAS memory layer under the Hopsworks namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hopsworks_memory_search(query: str, namespace: str = "hopsworks", k: int = 3) -> list:
    """Search OKTIMAS memory for Hopsworks notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hopsworks_get_info() -> dict:
    """Return Hopsworks integration info for discovery/registry."""
    return {
        "name": "Hopsworks",
        "repo": "https://github.com/logicalclocks/hopsworks",
        "license": "unverified",
        "kind": "adapter",
        "available": _HOPSWORKS_AVAILABLE,
        "load_error": _HOPSWORKS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hopsworks_available",
            "hopsworks_memory_add",
            "hopsworks_memory_search",
        ],
    }


__all__ = [
    "is_hopsworks_available",
    "hopsworks_memory_add",
    "hopsworks_memory_search",
    "hopsworks_get_info",
]

if _HOPSWORKS_AVAILABLE:
    _logger.info("Hopsworks adapter configured")
else:
    _logger.debug("Hopsworks adapter not configured")
