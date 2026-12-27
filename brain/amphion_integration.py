"""Amphion integration for OKTIMAS.

Amphion (unverified) [208] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/open-mmlab/Amphion

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AMPHION_URL',)
_AMPHION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AMPHION_ENDPOINT = _val
        break
_AMPHION_AVAILABLE = bool(_AMPHION_ENDPOINT)
_AMPHION_IMPORT_ERROR = None if _AMPHION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Amphion adapter"
)


_logger = logging.getLogger("oktimas.amphion")


def is_amphion_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AMPHION_AVAILABLE


def amphion_memory_add(text: str, namespace: str = "amphion") -> str:
    """Store a note in the OKTIMAS memory layer under the Amphion namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def amphion_memory_search(query: str, namespace: str = "amphion", k: int = 3) -> list:
    """Search OKTIMAS memory for Amphion notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def amphion_get_info() -> dict:
    """Return Amphion integration info for discovery/registry."""
    return {
        "name": "Amphion",
        "repo": "https://github.com/open-mmlab/Amphion",
        "license": "unverified",
        "kind": "adapter",
        "available": _AMPHION_AVAILABLE,
        "load_error": _AMPHION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_amphion_available",
            "amphion_memory_add",
            "amphion_memory_search",
        ],
    }


__all__ = [
    "is_amphion_available",
    "amphion_memory_add",
    "amphion_memory_search",
    "amphion_get_info",
]

if _AMPHION_AVAILABLE:
    _logger.info("Amphion adapter configured")
else:
    _logger.debug("Amphion adapter not configured")
