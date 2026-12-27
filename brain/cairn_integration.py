"""Cairn integration for OKTIMAS.

Cairn (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/oritera/cairn

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CAIRN_URL',)
_CAIRN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CAIRN_ENDPOINT = _val
        break
_CAIRN_AVAILABLE = bool(_CAIRN_ENDPOINT)
_CAIRN_IMPORT_ERROR = None if _CAIRN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cairn adapter"
)


_logger = logging.getLogger("oktimas.cairn")


def is_cairn_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CAIRN_AVAILABLE


def cairn_memory_add(text: str, namespace: str = "cairn") -> str:
    """Store a note in the OKTIMAS memory layer under the Cairn namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cairn_memory_search(query: str, namespace: str = "cairn", k: int = 3) -> list:
    """Search OKTIMAS memory for Cairn notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cairn_get_info() -> dict:
    """Return Cairn integration info for discovery/registry."""
    return {
        "name": "Cairn",
        "repo": "https://github.com/oritera/cairn",
        "license": "unverified",
        "kind": "adapter",
        "available": _CAIRN_AVAILABLE,
        "load_error": _CAIRN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cairn_available",
            "cairn_memory_add",
            "cairn_memory_search",
        ],
    }


__all__ = [
    "is_cairn_available",
    "cairn_memory_add",
    "cairn_memory_search",
    "cairn_get_info",
]

if _CAIRN_AVAILABLE:
    _logger.info("Cairn adapter configured")
else:
    _logger.debug("Cairn adapter not configured")
