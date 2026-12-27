"""Longhorn integration for OKTIMAS.

Longhorn (unverified) [386] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/longhorn/longhorn

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LONGHORN_URL',)
_LONGHORN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LONGHORN_ENDPOINT = _val
        break
_LONGHORN_AVAILABLE = bool(_LONGHORN_ENDPOINT)
_LONGHORN_IMPORT_ERROR = None if _LONGHORN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Longhorn adapter"
)


_logger = logging.getLogger("oktimas.longhorn")


def is_longhorn_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LONGHORN_AVAILABLE


def longhorn_memory_add(text: str, namespace: str = "longhorn") -> str:
    """Store a note in the OKTIMAS memory layer under the Longhorn namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def longhorn_memory_search(query: str, namespace: str = "longhorn", k: int = 3) -> list:
    """Search OKTIMAS memory for Longhorn notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def longhorn_get_info() -> dict:
    """Return Longhorn integration info for discovery/registry."""
    return {
        "name": "Longhorn",
        "repo": "https://github.com/longhorn/longhorn",
        "license": "unverified",
        "kind": "adapter",
        "available": _LONGHORN_AVAILABLE,
        "load_error": _LONGHORN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_longhorn_available",
            "longhorn_memory_add",
            "longhorn_memory_search",
        ],
    }


__all__ = [
    "is_longhorn_available",
    "longhorn_memory_add",
    "longhorn_memory_search",
    "longhorn_get_info",
]

if _LONGHORN_AVAILABLE:
    _logger.info("Longhorn adapter configured")
else:
    _logger.debug("Longhorn adapter not configured")
