"""Soketi integration for OKTIMAS.

Soketi (unverified) [441] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/soketi/soketi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SOKETI_URL',)
_SOKETI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SOKETI_ENDPOINT = _val
        break
_SOKETI_AVAILABLE = bool(_SOKETI_ENDPOINT)
_SOKETI_IMPORT_ERROR = None if _SOKETI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Soketi adapter"
)


_logger = logging.getLogger("oktimas.soketi")


def is_soketi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SOKETI_AVAILABLE


def soketi_memory_add(text: str, namespace: str = "soketi") -> str:
    """Store a note in the OKTIMAS memory layer under the Soketi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def soketi_memory_search(query: str, namespace: str = "soketi", k: int = 3) -> list:
    """Search OKTIMAS memory for Soketi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def soketi_get_info() -> dict:
    """Return Soketi integration info for discovery/registry."""
    return {
        "name": "Soketi",
        "repo": "https://github.com/soketi/soketi",
        "license": "unverified",
        "kind": "adapter",
        "available": _SOKETI_AVAILABLE,
        "load_error": _SOKETI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_soketi_available",
            "soketi_memory_add",
            "soketi_memory_search",
        ],
    }


__all__ = [
    "is_soketi_available",
    "soketi_memory_add",
    "soketi_memory_search",
    "soketi_get_info",
]

if _SOKETI_AVAILABLE:
    _logger.info("Soketi adapter configured")
else:
    _logger.debug("Soketi adapter not configured")
