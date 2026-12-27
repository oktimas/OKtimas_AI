"""OHDSI Atlas integration for OKTIMAS.

OHDSI Atlas (unverified) [959] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OHDSI/Atlas

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ATLAS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ATLAS_ENDPOINT = _val
        break
_ATLAS_AVAILABLE = bool(_ATLAS_ENDPOINT)
_ATLAS_IMPORT_ERROR = None if _ATLAS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OHDSI Atlas adapter"
)


_logger = logging.getLogger("oktimas.atlas")


def is_atlas_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ATLAS_AVAILABLE


def atlas_memory_add(text: str, namespace: str = "atlas") -> str:
    """Store a note in the OKTIMAS memory layer under the OHDSI Atlas namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def atlas_memory_search(query: str, namespace: str = "atlas", k: int = 3) -> list:
    """Search OKTIMAS memory for OHDSI Atlas notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def atlas_get_info() -> dict:
    """Return OHDSI Atlas integration info for discovery/registry."""
    return {
        "name": "OHDSI Atlas",
        "repo": "https://github.com/OHDSI/Atlas",
        "license": "unverified",
        "kind": "adapter",
        "available": _ATLAS_AVAILABLE,
        "load_error": _ATLAS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_atlas_available",
            "atlas_memory_add",
            "atlas_memory_search",
        ],
    }


__all__ = [
    "is_atlas_available",
    "atlas_memory_add",
    "atlas_memory_search",
    "atlas_get_info",
]

if _ATLAS_AVAILABLE:
    _logger.info("OHDSI Atlas adapter configured")
else:
    _logger.debug("OHDSI Atlas adapter not configured")
