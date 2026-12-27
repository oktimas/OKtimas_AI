"""Maestro integration for OKTIMAS.

Maestro (unverified) [52] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mobile-dev-inc/maestro

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAESTRO_URL',)
_MAESTRO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAESTRO_ENDPOINT = _val
        break
_MAESTRO_AVAILABLE = bool(_MAESTRO_ENDPOINT)
_MAESTRO_IMPORT_ERROR = None if _MAESTRO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Maestro adapter"
)


_logger = logging.getLogger("oktimas.maestro")


def is_maestro_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAESTRO_AVAILABLE


def maestro_memory_add(text: str, namespace: str = "maestro") -> str:
    """Store a note in the OKTIMAS memory layer under the Maestro namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def maestro_memory_search(query: str, namespace: str = "maestro", k: int = 3) -> list:
    """Search OKTIMAS memory for Maestro notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def maestro_get_info() -> dict:
    """Return Maestro integration info for discovery/registry."""
    return {
        "name": "Maestro",
        "repo": "https://github.com/mobile-dev-inc/maestro",
        "license": "unverified",
        "kind": "adapter",
        "available": _MAESTRO_AVAILABLE,
        "load_error": _MAESTRO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_maestro_available",
            "maestro_memory_add",
            "maestro_memory_search",
        ],
    }


__all__ = [
    "is_maestro_available",
    "maestro_memory_add",
    "maestro_memory_search",
    "maestro_get_info",
]

if _MAESTRO_AVAILABLE:
    _logger.info("Maestro adapter configured")
else:
    _logger.debug("Maestro adapter not configured")
