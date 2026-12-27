"""ARES integration for OKTIMAS.

ARES (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stanford-futuredata/ares

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ARES_URL',)
_ARES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ARES_ENDPOINT = _val
        break
_ARES_AVAILABLE = bool(_ARES_ENDPOINT)
_ARES_IMPORT_ERROR = None if _ARES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ARES adapter"
)


_logger = logging.getLogger("oktimas.ares")


def is_ares_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ARES_AVAILABLE


def ares_memory_add(text: str, namespace: str = "ares") -> str:
    """Store a note in the OKTIMAS memory layer under the ARES namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ares_memory_search(query: str, namespace: str = "ares", k: int = 3) -> list:
    """Search OKTIMAS memory for ARES notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ares_get_info() -> dict:
    """Return ARES integration info for discovery/registry."""
    return {
        "name": "ARES",
        "repo": "https://github.com/stanford-futuredata/ares",
        "license": "unverified",
        "kind": "adapter",
        "available": _ARES_AVAILABLE,
        "load_error": _ARES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ares_available",
            "ares_memory_add",
            "ares_memory_search",
        ],
    }


__all__ = [
    "is_ares_available",
    "ares_memory_add",
    "ares_memory_search",
    "ares_get_info",
]

if _ARES_AVAILABLE:
    _logger.info("ARES adapter configured")
else:
    _logger.debug("ARES adapter not configured")
