"""FAST-LIO integration for OKTIMAS.

FAST-LIO (unverified) [166] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hku-mars/FAST_LIO

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FAST_LIO_URL',)
_FAST_LIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FAST_LIO_ENDPOINT = _val
        break
_FAST_LIO_AVAILABLE = bool(_FAST_LIO_ENDPOINT)
_FAST_LIO_IMPORT_ERROR = None if _FAST_LIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FAST-LIO adapter"
)


_logger = logging.getLogger("oktimas.fast_lio")


def is_fast_lio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FAST_LIO_AVAILABLE


def fast_lio_memory_add(text: str, namespace: str = "fast_lio") -> str:
    """Store a note in the OKTIMAS memory layer under the FAST-LIO namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fast_lio_memory_search(query: str, namespace: str = "fast_lio", k: int = 3) -> list:
    """Search OKTIMAS memory for FAST-LIO notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fast_lio_get_info() -> dict:
    """Return FAST-LIO integration info for discovery/registry."""
    return {
        "name": "FAST-LIO",
        "repo": "https://github.com/hku-mars/FAST_LIO",
        "license": "unverified",
        "kind": "adapter",
        "available": _FAST_LIO_AVAILABLE,
        "load_error": _FAST_LIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fast_lio_available",
            "fast_lio_memory_add",
            "fast_lio_memory_search",
        ],
    }


__all__ = [
    "is_fast_lio_available",
    "fast_lio_memory_add",
    "fast_lio_memory_search",
    "fast_lio_get_info",
]

if _FAST_LIO_AVAILABLE:
    _logger.info("FAST-LIO adapter configured")
else:
    _logger.debug("FAST-LIO adapter not configured")
