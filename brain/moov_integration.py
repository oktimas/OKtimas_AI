"""Moov integration for OKTIMAS.

Moov (unverified) [493] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/moov-io/ach

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOOV_URL',)
_MOOV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOOV_ENDPOINT = _val
        break
_MOOV_AVAILABLE = bool(_MOOV_ENDPOINT)
_MOOV_IMPORT_ERROR = None if _MOOV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Moov adapter"
)


_logger = logging.getLogger("oktimas.moov")


def is_moov_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOOV_AVAILABLE


def moov_memory_add(text: str, namespace: str = "moov") -> str:
    """Store a note in the OKTIMAS memory layer under the Moov namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def moov_memory_search(query: str, namespace: str = "moov", k: int = 3) -> list:
    """Search OKTIMAS memory for Moov notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def moov_get_info() -> dict:
    """Return Moov integration info for discovery/registry."""
    return {
        "name": "Moov",
        "repo": "https://github.com/moov-io/ach",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOOV_AVAILABLE,
        "load_error": _MOOV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_moov_available",
            "moov_memory_add",
            "moov_memory_search",
        ],
    }


__all__ = [
    "is_moov_available",
    "moov_memory_add",
    "moov_memory_search",
    "moov_get_info",
]

if _MOOV_AVAILABLE:
    _logger.info("Moov adapter configured")
else:
    _logger.debug("Moov adapter not configured")
