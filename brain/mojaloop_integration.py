"""Mojaloop integration for OKTIMAS.

Mojaloop (unverified) [611] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mojaloop/mojaloop

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MOJALOOP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOJALOOP_ENDPOINT = _val
        break
_MOJALOOP_AVAILABLE = bool(_MOJALOOP_ENDPOINT)
_MOJALOOP_IMPORT_ERROR = None if _MOJALOOP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mojaloop adapter"
)


_logger = logging.getLogger("oktimas.mojaloop")


def is_mojaloop_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOJALOOP_AVAILABLE


def mojaloop_memory_add(text: str, namespace: str = "mojaloop") -> str:
    """Store a note in the OKTIMAS memory layer under the Mojaloop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mojaloop_memory_search(query: str, namespace: str = "mojaloop", k: int = 3) -> list:
    """Search OKTIMAS memory for Mojaloop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mojaloop_get_info() -> dict:
    """Return Mojaloop integration info for discovery/registry."""
    return {
        "name": "Mojaloop",
        "repo": "https://github.com/mojaloop/mojaloop",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOJALOOP_AVAILABLE,
        "load_error": _MOJALOOP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mojaloop_available",
            "mojaloop_memory_add",
            "mojaloop_memory_search",
        ],
    }


__all__ = [
    "is_mojaloop_available",
    "mojaloop_memory_add",
    "mojaloop_memory_search",
    "mojaloop_get_info",
]

if _MOJALOOP_AVAILABLE:
    _logger.info("Mojaloop adapter configured")
else:
    _logger.debug("Mojaloop adapter not configured")
