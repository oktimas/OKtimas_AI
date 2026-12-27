"""RuVector integration for OKTIMAS.

RuVector (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ruvnet/RuVector

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RUVECTOR_URL',)
_RUVECTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RUVECTOR_ENDPOINT = _val
        break
_RUVECTOR_AVAILABLE = bool(_RUVECTOR_ENDPOINT)
_RUVECTOR_IMPORT_ERROR = None if _RUVECTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RuVector adapter"
)


_logger = logging.getLogger("oktimas.ruvector")


def is_ruvector_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RUVECTOR_AVAILABLE


def ruvector_memory_add(text: str, namespace: str = "ruvector") -> str:
    """Store a note in the OKTIMAS memory layer under the RuVector namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ruvector_memory_search(query: str, namespace: str = "ruvector", k: int = 3) -> list:
    """Search OKTIMAS memory for RuVector notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ruvector_get_info() -> dict:
    """Return RuVector integration info for discovery/registry."""
    return {
        "name": "RuVector",
        "repo": "https://github.com/ruvnet/RuVector",
        "license": "unverified",
        "kind": "adapter",
        "available": _RUVECTOR_AVAILABLE,
        "load_error": _RUVECTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ruvector_available",
            "ruvector_memory_add",
            "ruvector_memory_search",
        ],
    }


__all__ = [
    "is_ruvector_available",
    "ruvector_memory_add",
    "ruvector_memory_search",
    "ruvector_get_info",
]

if _RUVECTOR_AVAILABLE:
    _logger.info("RuVector adapter configured")
else:
    _logger.debug("RuVector adapter not configured")
