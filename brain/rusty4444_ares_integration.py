"""ares integration for OKTIMAS.

ares (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rusty4444/ares

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RUSTY4444_ARES_URL',)
_RUSTY4444_ARES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RUSTY4444_ARES_ENDPOINT = _val
        break
_RUSTY4444_ARES_AVAILABLE = bool(_RUSTY4444_ARES_ENDPOINT)
_RUSTY4444_ARES_IMPORT_ERROR = None if _RUSTY4444_ARES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ares adapter"
)


_logger = logging.getLogger("oktimas.rusty4444_ares")


def is_rusty4444_ares_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RUSTY4444_ARES_AVAILABLE


def rusty4444_ares_memory_add(text: str, namespace: str = "rusty4444_ares") -> str:
    """Store a note in the OKTIMAS memory layer under the ares namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rusty4444_ares_memory_search(query: str, namespace: str = "rusty4444_ares", k: int = 3) -> list:
    """Search OKTIMAS memory for ares notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rusty4444_ares_get_info() -> dict:
    """Return ares integration info for discovery/registry."""
    return {
        "name": "ares",
        "repo": "https://github.com/rusty4444/ares",
        "license": "unverified",
        "kind": "adapter",
        "available": _RUSTY4444_ARES_AVAILABLE,
        "load_error": _RUSTY4444_ARES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rusty4444_ares_available",
            "rusty4444_ares_memory_add",
            "rusty4444_ares_memory_search",
        ],
    }


__all__ = [
    "is_rusty4444_ares_available",
    "rusty4444_ares_memory_add",
    "rusty4444_ares_memory_search",
    "rusty4444_ares_get_info",
]

if _RUSTY4444_ARES_AVAILABLE:
    _logger.info("ares adapter configured")
else:
    _logger.debug("ares adapter not configured")
