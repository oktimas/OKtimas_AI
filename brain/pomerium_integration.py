"""Pomerium integration for OKTIMAS.

Pomerium (unverified) [271] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pomerium/pomerium

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('POMERIUM_URL',)
_POMERIUM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _POMERIUM_ENDPOINT = _val
        break
_POMERIUM_AVAILABLE = bool(_POMERIUM_ENDPOINT)
_POMERIUM_IMPORT_ERROR = None if _POMERIUM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Pomerium adapter"
)


_logger = logging.getLogger("oktimas.pomerium")


def is_pomerium_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _POMERIUM_AVAILABLE


def pomerium_memory_add(text: str, namespace: str = "pomerium") -> str:
    """Store a note in the OKTIMAS memory layer under the Pomerium namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pomerium_memory_search(query: str, namespace: str = "pomerium", k: int = 3) -> list:
    """Search OKTIMAS memory for Pomerium notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pomerium_get_info() -> dict:
    """Return Pomerium integration info for discovery/registry."""
    return {
        "name": "Pomerium",
        "repo": "https://github.com/pomerium/pomerium",
        "license": "unverified",
        "kind": "adapter",
        "available": _POMERIUM_AVAILABLE,
        "load_error": _POMERIUM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pomerium_available",
            "pomerium_memory_add",
            "pomerium_memory_search",
        ],
    }


__all__ = [
    "is_pomerium_available",
    "pomerium_memory_add",
    "pomerium_memory_search",
    "pomerium_get_info",
]

if _POMERIUM_AVAILABLE:
    _logger.info("Pomerium adapter configured")
else:
    _logger.debug("Pomerium adapter not configured")
