"""athensresearch/athens integration for OKTIMAS.

athensresearch/athens (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/athensresearch/athens

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ATHENSRESEARCH_ATHENS_URL',)
_ATHENSRESEARCH_ATHENS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ATHENSRESEARCH_ATHENS_ENDPOINT = _val
        break
_ATHENSRESEARCH_ATHENS_AVAILABLE = bool(_ATHENSRESEARCH_ATHENS_ENDPOINT)
_ATHENSRESEARCH_ATHENS_IMPORT_ERROR = None if _ATHENSRESEARCH_ATHENS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the athensresearch/athens adapter"
)


_logger = logging.getLogger("oktimas.athensresearch_athens")


def is_athensresearch_athens_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ATHENSRESEARCH_ATHENS_AVAILABLE


def athensresearch_athens_memory_add(text: str, namespace: str = "athensresearch_athens") -> str:
    """Store a note in the OKTIMAS memory layer under the athensresearch/athens namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def athensresearch_athens_memory_search(query: str, namespace: str = "athensresearch_athens", k: int = 3) -> list:
    """Search OKTIMAS memory for athensresearch/athens notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def athensresearch_athens_get_info() -> dict:
    """Return athensresearch/athens integration info for discovery/registry."""
    return {
        "name": "athensresearch/athens",
        "repo": "https://github.com/athensresearch/athens",
        "license": "unverified",
        "kind": "adapter",
        "available": _ATHENSRESEARCH_ATHENS_AVAILABLE,
        "load_error": _ATHENSRESEARCH_ATHENS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_athensresearch_athens_available",
            "athensresearch_athens_memory_add",
            "athensresearch_athens_memory_search",
        ],
    }


__all__ = [
    "is_athensresearch_athens_available",
    "athensresearch_athens_memory_add",
    "athensresearch_athens_memory_search",
    "athensresearch_athens_get_info",
]

if _ATHENSRESEARCH_ATHENS_AVAILABLE:
    _logger.info("athensresearch/athens adapter configured")
else:
    _logger.debug("athensresearch/athens adapter not configured")
