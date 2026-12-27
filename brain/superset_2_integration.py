"""Superset integration for OKTIMAS.

Superset (unverified) [1196] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apache/superset

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SUPERSET_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUPERSET_2_ENDPOINT = _val
        break
_SUPERSET_2_AVAILABLE = bool(_SUPERSET_2_ENDPOINT)
_SUPERSET_2_IMPORT_ERROR = None if _SUPERSET_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Superset adapter"
)


_logger = logging.getLogger("oktimas.superset_2")


def is_superset_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUPERSET_2_AVAILABLE


def superset_2_memory_add(text: str, namespace: str = "superset_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Superset namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def superset_2_memory_search(query: str, namespace: str = "superset_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Superset notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def superset_2_get_info() -> dict:
    """Return Superset integration info for discovery/registry."""
    return {
        "name": "Superset",
        "repo": "https://github.com/apache/superset",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUPERSET_2_AVAILABLE,
        "load_error": _SUPERSET_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_superset_2_available",
            "superset_2_memory_add",
            "superset_2_memory_search",
        ],
    }


__all__ = [
    "is_superset_2_available",
    "superset_2_memory_add",
    "superset_2_memory_search",
    "superset_2_get_info",
]

if _SUPERSET_2_AVAILABLE:
    _logger.info("Superset adapter configured")
else:
    _logger.debug("Superset adapter not configured")
