"""greenbone/gvmd integration for OKTIMAS.

greenbone/gvmd (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/greenbone/gvmd

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GREENBONE_GVMD_URL',)
_GREENBONE_GVMD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GREENBONE_GVMD_ENDPOINT = _val
        break
_GREENBONE_GVMD_AVAILABLE = bool(_GREENBONE_GVMD_ENDPOINT)
_GREENBONE_GVMD_IMPORT_ERROR = None if _GREENBONE_GVMD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the greenbone/gvmd adapter"
)


_logger = logging.getLogger("oktimas.greenbone_gvmd")


def is_greenbone_gvmd_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GREENBONE_GVMD_AVAILABLE


def greenbone_gvmd_memory_add(text: str, namespace: str = "greenbone_gvmd") -> str:
    """Store a note in the OKTIMAS memory layer under the greenbone/gvmd namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def greenbone_gvmd_memory_search(query: str, namespace: str = "greenbone_gvmd", k: int = 3) -> list:
    """Search OKTIMAS memory for greenbone/gvmd notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def greenbone_gvmd_get_info() -> dict:
    """Return greenbone/gvmd integration info for discovery/registry."""
    return {
        "name": "greenbone/gvmd",
        "repo": "https://github.com/greenbone/gvmd",
        "license": "unverified",
        "kind": "adapter",
        "available": _GREENBONE_GVMD_AVAILABLE,
        "load_error": _GREENBONE_GVMD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_greenbone_gvmd_available",
            "greenbone_gvmd_memory_add",
            "greenbone_gvmd_memory_search",
        ],
    }


__all__ = [
    "is_greenbone_gvmd_available",
    "greenbone_gvmd_memory_add",
    "greenbone_gvmd_memory_search",
    "greenbone_gvmd_get_info",
]

if _GREENBONE_GVMD_AVAILABLE:
    _logger.info("greenbone/gvmd adapter configured")
else:
    _logger.debug("greenbone/gvmd adapter not configured")
