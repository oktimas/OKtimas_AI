"""Quartz/Chartbuilder integration for OKTIMAS.

Quartz/Chartbuilder (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Quartz/Chartbuilder

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QUARTZ_CHARTBUILDER_URL',)
_QUARTZ_CHARTBUILDER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QUARTZ_CHARTBUILDER_ENDPOINT = _val
        break
_QUARTZ_CHARTBUILDER_AVAILABLE = bool(_QUARTZ_CHARTBUILDER_ENDPOINT)
_QUARTZ_CHARTBUILDER_IMPORT_ERROR = None if _QUARTZ_CHARTBUILDER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Quartz/Chartbuilder adapter"
)


_logger = logging.getLogger("oktimas.quartz_chartbuilder")


def is_quartz_chartbuilder_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QUARTZ_CHARTBUILDER_AVAILABLE


def quartz_chartbuilder_memory_add(text: str, namespace: str = "quartz_chartbuilder") -> str:
    """Store a note in the OKTIMAS memory layer under the Quartz/Chartbuilder namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def quartz_chartbuilder_memory_search(query: str, namespace: str = "quartz_chartbuilder", k: int = 3) -> list:
    """Search OKTIMAS memory for Quartz/Chartbuilder notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def quartz_chartbuilder_get_info() -> dict:
    """Return Quartz/Chartbuilder integration info for discovery/registry."""
    return {
        "name": "Quartz/Chartbuilder",
        "repo": "https://github.com/Quartz/Chartbuilder",
        "license": "unverified",
        "kind": "adapter",
        "available": _QUARTZ_CHARTBUILDER_AVAILABLE,
        "load_error": _QUARTZ_CHARTBUILDER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_quartz_chartbuilder_available",
            "quartz_chartbuilder_memory_add",
            "quartz_chartbuilder_memory_search",
        ],
    }


__all__ = [
    "is_quartz_chartbuilder_available",
    "quartz_chartbuilder_memory_add",
    "quartz_chartbuilder_memory_search",
    "quartz_chartbuilder_get_info",
]

if _QUARTZ_CHARTBUILDER_AVAILABLE:
    _logger.info("Quartz/Chartbuilder adapter configured")
else:
    _logger.debug("Quartz/Chartbuilder adapter not configured")
