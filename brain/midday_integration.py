"""Midday integration for OKTIMAS.

Midday (unverified) [574] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/midday-ai/midday

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MIDDAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MIDDAY_ENDPOINT = _val
        break
_MIDDAY_AVAILABLE = bool(_MIDDAY_ENDPOINT)
_MIDDAY_IMPORT_ERROR = None if _MIDDAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Midday adapter"
)


_logger = logging.getLogger("oktimas.midday")


def is_midday_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MIDDAY_AVAILABLE


def midday_memory_add(text: str, namespace: str = "midday") -> str:
    """Store a note in the OKTIMAS memory layer under the Midday namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def midday_memory_search(query: str, namespace: str = "midday", k: int = 3) -> list:
    """Search OKTIMAS memory for Midday notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def midday_get_info() -> dict:
    """Return Midday integration info for discovery/registry."""
    return {
        "name": "Midday",
        "repo": "https://github.com/midday-ai/midday",
        "license": "unverified",
        "kind": "adapter",
        "available": _MIDDAY_AVAILABLE,
        "load_error": _MIDDAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_midday_available",
            "midday_memory_add",
            "midday_memory_search",
        ],
    }


__all__ = [
    "is_midday_available",
    "midday_memory_add",
    "midday_memory_search",
    "midday_get_info",
]

if _MIDDAY_AVAILABLE:
    _logger.info("Midday adapter configured")
else:
    _logger.debug("Midday adapter not configured")
