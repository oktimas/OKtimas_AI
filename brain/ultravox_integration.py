"""Ultravox integration for OKTIMAS.

Ultravox (unverified) [721] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fixie-ai/ultravox

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ULTRAVOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ULTRAVOX_ENDPOINT = _val
        break
_ULTRAVOX_AVAILABLE = bool(_ULTRAVOX_ENDPOINT)
_ULTRAVOX_IMPORT_ERROR = None if _ULTRAVOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Ultravox adapter"
)


_logger = logging.getLogger("oktimas.ultravox")


def is_ultravox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ULTRAVOX_AVAILABLE


def ultravox_memory_add(text: str, namespace: str = "ultravox") -> str:
    """Store a note in the OKTIMAS memory layer under the Ultravox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ultravox_memory_search(query: str, namespace: str = "ultravox", k: int = 3) -> list:
    """Search OKTIMAS memory for Ultravox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ultravox_get_info() -> dict:
    """Return Ultravox integration info for discovery/registry."""
    return {
        "name": "Ultravox",
        "repo": "https://github.com/fixie-ai/ultravox",
        "license": "unverified",
        "kind": "adapter",
        "available": _ULTRAVOX_AVAILABLE,
        "load_error": _ULTRAVOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ultravox_available",
            "ultravox_memory_add",
            "ultravox_memory_search",
        ],
    }


__all__ = [
    "is_ultravox_available",
    "ultravox_memory_add",
    "ultravox_memory_search",
    "ultravox_get_info",
]

if _ULTRAVOX_AVAILABLE:
    _logger.info("Ultravox adapter configured")
else:
    _logger.debug("Ultravox adapter not configured")
