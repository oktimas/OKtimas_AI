"""Memov integration for OKTIMAS.

Memov (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/memovai/memov

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEMOV_URL',)
_MEMOV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEMOV_ENDPOINT = _val
        break
_MEMOV_AVAILABLE = bool(_MEMOV_ENDPOINT)
_MEMOV_IMPORT_ERROR = None if _MEMOV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Memov adapter"
)


_logger = logging.getLogger("oktimas.memov")


def is_memov_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEMOV_AVAILABLE


def memov_memory_add(text: str, namespace: str = "memov") -> str:
    """Store a note in the OKTIMAS memory layer under the Memov namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def memov_memory_search(query: str, namespace: str = "memov", k: int = 3) -> list:
    """Search OKTIMAS memory for Memov notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def memov_get_info() -> dict:
    """Return Memov integration info for discovery/registry."""
    return {
        "name": "Memov",
        "repo": "https://github.com/memovai/memov",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEMOV_AVAILABLE,
        "load_error": _MEMOV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_memov_available",
            "memov_memory_add",
            "memov_memory_search",
        ],
    }


__all__ = [
    "is_memov_available",
    "memov_memory_add",
    "memov_memory_search",
    "memov_get_info",
]

if _MEMOV_AVAILABLE:
    _logger.info("Memov adapter configured")
else:
    _logger.debug("Memov adapter not configured")
