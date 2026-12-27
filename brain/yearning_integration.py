"""Yearning integration for OKTIMAS.

Yearning (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cookiey/yearning

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YEARNING_URL',)
_YEARNING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YEARNING_ENDPOINT = _val
        break
_YEARNING_AVAILABLE = bool(_YEARNING_ENDPOINT)
_YEARNING_IMPORT_ERROR = None if _YEARNING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Yearning adapter"
)


_logger = logging.getLogger("oktimas.yearning")


def is_yearning_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YEARNING_AVAILABLE


def yearning_memory_add(text: str, namespace: str = "yearning") -> str:
    """Store a note in the OKTIMAS memory layer under the Yearning namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yearning_memory_search(query: str, namespace: str = "yearning", k: int = 3) -> list:
    """Search OKTIMAS memory for Yearning notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yearning_get_info() -> dict:
    """Return Yearning integration info for discovery/registry."""
    return {
        "name": "Yearning",
        "repo": "https://github.com/cookiey/yearning",
        "license": "unverified",
        "kind": "adapter",
        "available": _YEARNING_AVAILABLE,
        "load_error": _YEARNING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yearning_available",
            "yearning_memory_add",
            "yearning_memory_search",
        ],
    }


__all__ = [
    "is_yearning_available",
    "yearning_memory_add",
    "yearning_memory_search",
    "yearning_get_info",
]

if _YEARNING_AVAILABLE:
    _logger.info("Yearning adapter configured")
else:
    _logger.debug("Yearning adapter not configured")
