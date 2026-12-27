"""rikkahub integration for OKTIMAS.

rikkahub (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rikkahub/rikkahub

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RIKKAHUB_URL',)
_RIKKAHUB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RIKKAHUB_ENDPOINT = _val
        break
_RIKKAHUB_AVAILABLE = bool(_RIKKAHUB_ENDPOINT)
_RIKKAHUB_IMPORT_ERROR = None if _RIKKAHUB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rikkahub adapter"
)


_logger = logging.getLogger("oktimas.rikkahub")


def is_rikkahub_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RIKKAHUB_AVAILABLE


def rikkahub_memory_add(text: str, namespace: str = "rikkahub") -> str:
    """Store a note in the OKTIMAS memory layer under the rikkahub namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rikkahub_memory_search(query: str, namespace: str = "rikkahub", k: int = 3) -> list:
    """Search OKTIMAS memory for rikkahub notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rikkahub_get_info() -> dict:
    """Return rikkahub integration info for discovery/registry."""
    return {
        "name": "rikkahub",
        "repo": "https://github.com/rikkahub/rikkahub",
        "license": "unverified",
        "kind": "adapter",
        "available": _RIKKAHUB_AVAILABLE,
        "load_error": _RIKKAHUB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rikkahub_available",
            "rikkahub_memory_add",
            "rikkahub_memory_search",
        ],
    }


__all__ = [
    "is_rikkahub_available",
    "rikkahub_memory_add",
    "rikkahub_memory_search",
    "rikkahub_get_info",
]

if _RIKKAHUB_AVAILABLE:
    _logger.info("rikkahub adapter configured")
else:
    _logger.debug("rikkahub adapter not configured")
