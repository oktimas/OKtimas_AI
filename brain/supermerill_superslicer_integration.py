"""supermerill/SuperSlicer integration for OKTIMAS.

supermerill/SuperSlicer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/supermerill/SuperSlicer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUPERMERILL_SUPERSLICER_URL',)
_SUPERMERILL_SUPERSLICER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUPERMERILL_SUPERSLICER_ENDPOINT = _val
        break
_SUPERMERILL_SUPERSLICER_AVAILABLE = bool(_SUPERMERILL_SUPERSLICER_ENDPOINT)
_SUPERMERILL_SUPERSLICER_IMPORT_ERROR = None if _SUPERMERILL_SUPERSLICER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the supermerill/SuperSlicer adapter"
)


_logger = logging.getLogger("oktimas.supermerill_superslicer")


def is_supermerill_superslicer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUPERMERILL_SUPERSLICER_AVAILABLE


def supermerill_superslicer_memory_add(text: str, namespace: str = "supermerill_superslicer") -> str:
    """Store a note in the OKTIMAS memory layer under the supermerill/SuperSlicer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def supermerill_superslicer_memory_search(query: str, namespace: str = "supermerill_superslicer", k: int = 3) -> list:
    """Search OKTIMAS memory for supermerill/SuperSlicer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def supermerill_superslicer_get_info() -> dict:
    """Return supermerill/SuperSlicer integration info for discovery/registry."""
    return {
        "name": "supermerill/SuperSlicer",
        "repo": "https://github.com/supermerill/SuperSlicer",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUPERMERILL_SUPERSLICER_AVAILABLE,
        "load_error": _SUPERMERILL_SUPERSLICER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_supermerill_superslicer_available",
            "supermerill_superslicer_memory_add",
            "supermerill_superslicer_memory_search",
        ],
    }


__all__ = [
    "is_supermerill_superslicer_available",
    "supermerill_superslicer_memory_add",
    "supermerill_superslicer_memory_search",
    "supermerill_superslicer_get_info",
]

if _SUPERMERILL_SUPERSLICER_AVAILABLE:
    _logger.info("supermerill/SuperSlicer adapter configured")
else:
    _logger.debug("supermerill/SuperSlicer adapter not configured")
