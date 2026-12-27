"""Unmute integration for OKTIMAS.

Unmute (unverified) [199] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kyutai-labs/unmute

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UNMUTE_URL',)
_UNMUTE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UNMUTE_ENDPOINT = _val
        break
_UNMUTE_AVAILABLE = bool(_UNMUTE_ENDPOINT)
_UNMUTE_IMPORT_ERROR = None if _UNMUTE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Unmute adapter"
)


_logger = logging.getLogger("oktimas.unmute")


def is_unmute_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UNMUTE_AVAILABLE


def unmute_memory_add(text: str, namespace: str = "unmute") -> str:
    """Store a note in the OKTIMAS memory layer under the Unmute namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def unmute_memory_search(query: str, namespace: str = "unmute", k: int = 3) -> list:
    """Search OKTIMAS memory for Unmute notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def unmute_get_info() -> dict:
    """Return Unmute integration info for discovery/registry."""
    return {
        "name": "Unmute",
        "repo": "https://github.com/kyutai-labs/unmute",
        "license": "unverified",
        "kind": "adapter",
        "available": _UNMUTE_AVAILABLE,
        "load_error": _UNMUTE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_unmute_available",
            "unmute_memory_add",
            "unmute_memory_search",
        ],
    }


__all__ = [
    "is_unmute_available",
    "unmute_memory_add",
    "unmute_memory_search",
    "unmute_get_info",
]

if _UNMUTE_AVAILABLE:
    _logger.info("Unmute adapter configured")
else:
    _logger.debug("Unmute adapter not configured")
