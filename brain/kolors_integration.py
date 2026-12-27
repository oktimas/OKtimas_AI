"""Kolors integration for OKTIMAS.

Kolors (unverified) [571] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Kwai-Kolors/Kolors

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KOLORS_URL',)
_KOLORS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KOLORS_ENDPOINT = _val
        break
_KOLORS_AVAILABLE = bool(_KOLORS_ENDPOINT)
_KOLORS_IMPORT_ERROR = None if _KOLORS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kolors adapter"
)


_logger = logging.getLogger("oktimas.kolors")


def is_kolors_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KOLORS_AVAILABLE


def kolors_memory_add(text: str, namespace: str = "kolors") -> str:
    """Store a note in the OKTIMAS memory layer under the Kolors namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kolors_memory_search(query: str, namespace: str = "kolors", k: int = 3) -> list:
    """Search OKTIMAS memory for Kolors notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kolors_get_info() -> dict:
    """Return Kolors integration info for discovery/registry."""
    return {
        "name": "Kolors",
        "repo": "https://github.com/Kwai-Kolors/Kolors",
        "license": "unverified",
        "kind": "adapter",
        "available": _KOLORS_AVAILABLE,
        "load_error": _KOLORS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kolors_available",
            "kolors_memory_add",
            "kolors_memory_search",
        ],
    }


__all__ = [
    "is_kolors_available",
    "kolors_memory_add",
    "kolors_memory_search",
    "kolors_get_info",
]

if _KOLORS_AVAILABLE:
    _logger.info("Kolors adapter configured")
else:
    _logger.debug("Kolors adapter not configured")
