"""freebuff integration for OKTIMAS.

freebuff (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CodebuffAI/freebuff

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FREEBUFF_URL',)
_FREEBUFF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FREEBUFF_ENDPOINT = _val
        break
_FREEBUFF_AVAILABLE = bool(_FREEBUFF_ENDPOINT)
_FREEBUFF_IMPORT_ERROR = None if _FREEBUFF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the freebuff adapter"
)


_logger = logging.getLogger("oktimas.freebuff")


def is_freebuff_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FREEBUFF_AVAILABLE


def freebuff_memory_add(text: str, namespace: str = "freebuff") -> str:
    """Store a note in the OKTIMAS memory layer under the freebuff namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def freebuff_memory_search(query: str, namespace: str = "freebuff", k: int = 3) -> list:
    """Search OKTIMAS memory for freebuff notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def freebuff_get_info() -> dict:
    """Return freebuff integration info for discovery/registry."""
    return {
        "name": "freebuff",
        "repo": "https://github.com/CodebuffAI/freebuff",
        "license": "unverified",
        "kind": "adapter",
        "available": _FREEBUFF_AVAILABLE,
        "load_error": _FREEBUFF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_freebuff_available",
            "freebuff_memory_add",
            "freebuff_memory_search",
        ],
    }


__all__ = [
    "is_freebuff_available",
    "freebuff_memory_add",
    "freebuff_memory_search",
    "freebuff_get_info",
]

if _FREEBUFF_AVAILABLE:
    _logger.info("freebuff adapter configured")
else:
    _logger.debug("freebuff adapter not configured")
