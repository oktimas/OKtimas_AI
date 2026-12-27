"""Mimir integration for OKTIMAS.

Mimir (unverified) [394] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/grafana/mimir

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MIMIR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MIMIR_ENDPOINT = _val
        break
_MIMIR_AVAILABLE = bool(_MIMIR_ENDPOINT)
_MIMIR_IMPORT_ERROR = None if _MIMIR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mimir adapter"
)


_logger = logging.getLogger("oktimas.mimir")


def is_mimir_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MIMIR_AVAILABLE


def mimir_memory_add(text: str, namespace: str = "mimir") -> str:
    """Store a note in the OKTIMAS memory layer under the Mimir namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mimir_memory_search(query: str, namespace: str = "mimir", k: int = 3) -> list:
    """Search OKTIMAS memory for Mimir notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mimir_get_info() -> dict:
    """Return Mimir integration info for discovery/registry."""
    return {
        "name": "Mimir",
        "repo": "https://github.com/grafana/mimir",
        "license": "unverified",
        "kind": "adapter",
        "available": _MIMIR_AVAILABLE,
        "load_error": _MIMIR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mimir_available",
            "mimir_memory_add",
            "mimir_memory_search",
        ],
    }


__all__ = [
    "is_mimir_available",
    "mimir_memory_add",
    "mimir_memory_search",
    "mimir_get_info",
]

if _MIMIR_AVAILABLE:
    _logger.info("Mimir adapter configured")
else:
    _logger.debug("Mimir adapter not configured")
