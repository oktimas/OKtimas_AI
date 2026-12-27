"""hedgedoc/hedgedoc integration for OKTIMAS.

hedgedoc/hedgedoc (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hedgedoc/hedgedoc

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HEDGEDOC_HEDGEDOC_URL',)
_HEDGEDOC_HEDGEDOC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HEDGEDOC_HEDGEDOC_ENDPOINT = _val
        break
_HEDGEDOC_HEDGEDOC_AVAILABLE = bool(_HEDGEDOC_HEDGEDOC_ENDPOINT)
_HEDGEDOC_HEDGEDOC_IMPORT_ERROR = None if _HEDGEDOC_HEDGEDOC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hedgedoc/hedgedoc adapter"
)


_logger = logging.getLogger("oktimas.hedgedoc_hedgedoc")


def is_hedgedoc_hedgedoc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HEDGEDOC_HEDGEDOC_AVAILABLE


def hedgedoc_hedgedoc_memory_add(text: str, namespace: str = "hedgedoc_hedgedoc") -> str:
    """Store a note in the OKTIMAS memory layer under the hedgedoc/hedgedoc namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hedgedoc_hedgedoc_memory_search(query: str, namespace: str = "hedgedoc_hedgedoc", k: int = 3) -> list:
    """Search OKTIMAS memory for hedgedoc/hedgedoc notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hedgedoc_hedgedoc_get_info() -> dict:
    """Return hedgedoc/hedgedoc integration info for discovery/registry."""
    return {
        "name": "hedgedoc/hedgedoc",
        "repo": "https://github.com/hedgedoc/hedgedoc",
        "license": "unverified",
        "kind": "adapter",
        "available": _HEDGEDOC_HEDGEDOC_AVAILABLE,
        "load_error": _HEDGEDOC_HEDGEDOC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hedgedoc_hedgedoc_available",
            "hedgedoc_hedgedoc_memory_add",
            "hedgedoc_hedgedoc_memory_search",
        ],
    }


__all__ = [
    "is_hedgedoc_hedgedoc_available",
    "hedgedoc_hedgedoc_memory_add",
    "hedgedoc_hedgedoc_memory_search",
    "hedgedoc_hedgedoc_get_info",
]

if _HEDGEDOC_HEDGEDOC_AVAILABLE:
    _logger.info("hedgedoc/hedgedoc adapter configured")
else:
    _logger.debug("hedgedoc/hedgedoc adapter not configured")
