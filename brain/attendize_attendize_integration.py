"""Attendize/Attendize integration for OKTIMAS.

Attendize/Attendize (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Attendize/Attendize

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ATTENDIZE_ATTENDIZE_URL',)
_ATTENDIZE_ATTENDIZE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ATTENDIZE_ATTENDIZE_ENDPOINT = _val
        break
_ATTENDIZE_ATTENDIZE_AVAILABLE = bool(_ATTENDIZE_ATTENDIZE_ENDPOINT)
_ATTENDIZE_ATTENDIZE_IMPORT_ERROR = None if _ATTENDIZE_ATTENDIZE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Attendize/Attendize adapter"
)


_logger = logging.getLogger("oktimas.attendize_attendize")


def is_attendize_attendize_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ATTENDIZE_ATTENDIZE_AVAILABLE


def attendize_attendize_memory_add(text: str, namespace: str = "attendize_attendize") -> str:
    """Store a note in the OKTIMAS memory layer under the Attendize/Attendize namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def attendize_attendize_memory_search(query: str, namespace: str = "attendize_attendize", k: int = 3) -> list:
    """Search OKTIMAS memory for Attendize/Attendize notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def attendize_attendize_get_info() -> dict:
    """Return Attendize/Attendize integration info for discovery/registry."""
    return {
        "name": "Attendize/Attendize",
        "repo": "https://github.com/Attendize/Attendize",
        "license": "unverified",
        "kind": "adapter",
        "available": _ATTENDIZE_ATTENDIZE_AVAILABLE,
        "load_error": _ATTENDIZE_ATTENDIZE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_attendize_attendize_available",
            "attendize_attendize_memory_add",
            "attendize_attendize_memory_search",
        ],
    }


__all__ = [
    "is_attendize_attendize_available",
    "attendize_attendize_memory_add",
    "attendize_attendize_memory_search",
    "attendize_attendize_get_info",
]

if _ATTENDIZE_ATTENDIZE_AVAILABLE:
    _logger.info("Attendize/Attendize adapter configured")
else:
    _logger.debug("Attendize/Attendize adapter not configured")
