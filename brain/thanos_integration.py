"""Thanos integration for OKTIMAS.

Thanos (unverified) [395] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thanos-io/thanos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_THANOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _THANOS_ENDPOINT = _val
        break
_THANOS_AVAILABLE = bool(_THANOS_ENDPOINT)
_THANOS_IMPORT_ERROR = None if _THANOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Thanos adapter"
)


_logger = logging.getLogger("oktimas.thanos")


def is_thanos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _THANOS_AVAILABLE


def thanos_memory_add(text: str, namespace: str = "thanos") -> str:
    """Store a note in the OKTIMAS memory layer under the Thanos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def thanos_memory_search(query: str, namespace: str = "thanos", k: int = 3) -> list:
    """Search OKTIMAS memory for Thanos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def thanos_get_info() -> dict:
    """Return Thanos integration info for discovery/registry."""
    return {
        "name": "Thanos",
        "repo": "https://github.com/thanos-io/thanos",
        "license": "unverified",
        "kind": "adapter",
        "available": _THANOS_AVAILABLE,
        "load_error": _THANOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_thanos_available",
            "thanos_memory_add",
            "thanos_memory_search",
        ],
    }


__all__ = [
    "is_thanos_available",
    "thanos_memory_add",
    "thanos_memory_search",
    "thanos_get_info",
]

if _THANOS_AVAILABLE:
    _logger.info("Thanos adapter configured")
else:
    _logger.debug("Thanos adapter not configured")
