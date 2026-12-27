"""Volcano integration for OKTIMAS.

Volcano (unverified) [346] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/volcano-sh/volcano

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VOLCANO_URL',)
_VOLCANO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VOLCANO_ENDPOINT = _val
        break
_VOLCANO_AVAILABLE = bool(_VOLCANO_ENDPOINT)
_VOLCANO_IMPORT_ERROR = None if _VOLCANO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Volcano adapter"
)


_logger = logging.getLogger("oktimas.volcano")


def is_volcano_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VOLCANO_AVAILABLE


def volcano_memory_add(text: str, namespace: str = "volcano") -> str:
    """Store a note in the OKTIMAS memory layer under the Volcano namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def volcano_memory_search(query: str, namespace: str = "volcano", k: int = 3) -> list:
    """Search OKTIMAS memory for Volcano notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def volcano_get_info() -> dict:
    """Return Volcano integration info for discovery/registry."""
    return {
        "name": "Volcano",
        "repo": "https://github.com/volcano-sh/volcano",
        "license": "unverified",
        "kind": "adapter",
        "available": _VOLCANO_AVAILABLE,
        "load_error": _VOLCANO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_volcano_available",
            "volcano_memory_add",
            "volcano_memory_search",
        ],
    }


__all__ = [
    "is_volcano_available",
    "volcano_memory_add",
    "volcano_memory_search",
    "volcano_get_info",
]

if _VOLCANO_AVAILABLE:
    _logger.info("Volcano adapter configured")
else:
    _logger.debug("Volcano adapter not configured")
