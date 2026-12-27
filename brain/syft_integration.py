"""Syft integration for OKTIMAS.

Syft (unverified) [430] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anchore/syft

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SYFT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SYFT_ENDPOINT = _val
        break
_SYFT_AVAILABLE = bool(_SYFT_ENDPOINT)
_SYFT_IMPORT_ERROR = None if _SYFT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Syft adapter"
)


_logger = logging.getLogger("oktimas.syft")


def is_syft_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SYFT_AVAILABLE


def syft_memory_add(text: str, namespace: str = "syft") -> str:
    """Store a note in the OKTIMAS memory layer under the Syft namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def syft_memory_search(query: str, namespace: str = "syft", k: int = 3) -> list:
    """Search OKTIMAS memory for Syft notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def syft_get_info() -> dict:
    """Return Syft integration info for discovery/registry."""
    return {
        "name": "Syft",
        "repo": "https://github.com/anchore/syft",
        "license": "unverified",
        "kind": "adapter",
        "available": _SYFT_AVAILABLE,
        "load_error": _SYFT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_syft_available",
            "syft_memory_add",
            "syft_memory_search",
        ],
    }


__all__ = [
    "is_syft_available",
    "syft_memory_add",
    "syft_memory_search",
    "syft_get_info",
]

if _SYFT_AVAILABLE:
    _logger.info("Syft adapter configured")
else:
    _logger.debug("Syft adapter not configured")
