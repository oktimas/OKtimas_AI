"""sculta integration for OKTIMAS.

sculta (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wrong-nebula/sculta

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SCULTA_URL',)
_SCULTA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCULTA_ENDPOINT = _val
        break
_SCULTA_AVAILABLE = bool(_SCULTA_ENDPOINT)
_SCULTA_IMPORT_ERROR = None if _SCULTA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sculta adapter"
)


_logger = logging.getLogger("oktimas.sculta")


def is_sculta_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCULTA_AVAILABLE


def sculta_memory_add(text: str, namespace: str = "sculta") -> str:
    """Store a note in the OKTIMAS memory layer under the sculta namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sculta_memory_search(query: str, namespace: str = "sculta", k: int = 3) -> list:
    """Search OKTIMAS memory for sculta notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sculta_get_info() -> dict:
    """Return sculta integration info for discovery/registry."""
    return {
        "name": "sculta",
        "repo": "https://github.com/wrong-nebula/sculta",
        "license": "unverified",
        "kind": "adapter",
        "available": _SCULTA_AVAILABLE,
        "load_error": _SCULTA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sculta_available",
            "sculta_memory_add",
            "sculta_memory_search",
        ],
    }


__all__ = [
    "is_sculta_available",
    "sculta_memory_add",
    "sculta_memory_search",
    "sculta_get_info",
]

if _SCULTA_AVAILABLE:
    _logger.info("sculta adapter configured")
else:
    _logger.debug("sculta adapter not configured")
