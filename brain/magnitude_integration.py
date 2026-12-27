"""Magnitude integration for OKTIMAS.

Magnitude (unverified) [12] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/magnitudedev/magnitude

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAGNITUDE_URL',)
_MAGNITUDE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAGNITUDE_ENDPOINT = _val
        break
_MAGNITUDE_AVAILABLE = bool(_MAGNITUDE_ENDPOINT)
_MAGNITUDE_IMPORT_ERROR = None if _MAGNITUDE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Magnitude adapter"
)


_logger = logging.getLogger("oktimas.magnitude")


def is_magnitude_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAGNITUDE_AVAILABLE


def magnitude_memory_add(text: str, namespace: str = "magnitude") -> str:
    """Store a note in the OKTIMAS memory layer under the Magnitude namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def magnitude_memory_search(query: str, namespace: str = "magnitude", k: int = 3) -> list:
    """Search OKTIMAS memory for Magnitude notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def magnitude_get_info() -> dict:
    """Return Magnitude integration info for discovery/registry."""
    return {
        "name": "Magnitude",
        "repo": "https://github.com/magnitudedev/magnitude",
        "license": "unverified",
        "kind": "adapter",
        "available": _MAGNITUDE_AVAILABLE,
        "load_error": _MAGNITUDE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_magnitude_available",
            "magnitude_memory_add",
            "magnitude_memory_search",
        ],
    }


__all__ = [
    "is_magnitude_available",
    "magnitude_memory_add",
    "magnitude_memory_search",
    "magnitude_get_info",
]

if _MAGNITUDE_AVAILABLE:
    _logger.info("Magnitude adapter configured")
else:
    _logger.debug("Magnitude adapter not configured")
