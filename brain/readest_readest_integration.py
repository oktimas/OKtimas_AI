"""readest/readest integration for OKTIMAS.

readest/readest (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/readest/readest

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('READEST_READEST_URL',)
_READEST_READEST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _READEST_READEST_ENDPOINT = _val
        break
_READEST_READEST_AVAILABLE = bool(_READEST_READEST_ENDPOINT)
_READEST_READEST_IMPORT_ERROR = None if _READEST_READEST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the readest/readest adapter"
)


_logger = logging.getLogger("oktimas.readest_readest")


def is_readest_readest_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _READEST_READEST_AVAILABLE


def readest_readest_memory_add(text: str, namespace: str = "readest_readest") -> str:
    """Store a note in the OKTIMAS memory layer under the readest/readest namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def readest_readest_memory_search(query: str, namespace: str = "readest_readest", k: int = 3) -> list:
    """Search OKTIMAS memory for readest/readest notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def readest_readest_get_info() -> dict:
    """Return readest/readest integration info for discovery/registry."""
    return {
        "name": "readest/readest",
        "repo": "https://github.com/readest/readest",
        "license": "unverified",
        "kind": "adapter",
        "available": _READEST_READEST_AVAILABLE,
        "load_error": _READEST_READEST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_readest_readest_available",
            "readest_readest_memory_add",
            "readest_readest_memory_search",
        ],
    }


__all__ = [
    "is_readest_readest_available",
    "readest_readest_memory_add",
    "readest_readest_memory_search",
    "readest_readest_get_info",
]

if _READEST_READEST_AVAILABLE:
    _logger.info("readest/readest adapter configured")
else:
    _logger.debug("readest/readest adapter not configured")
