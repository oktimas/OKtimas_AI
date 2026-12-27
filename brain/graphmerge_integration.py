"""graphmerge integration for OKTIMAS.

graphmerge (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/INTFREE/GraphMerge

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GRAPHMERGE_URL',)
_GRAPHMERGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GRAPHMERGE_ENDPOINT = _val
        break
_GRAPHMERGE_AVAILABLE = bool(_GRAPHMERGE_ENDPOINT)
_GRAPHMERGE_IMPORT_ERROR = None if _GRAPHMERGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the graphmerge adapter"
)


_logger = logging.getLogger("oktimas.graphmerge")


def is_graphmerge_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GRAPHMERGE_AVAILABLE


def graphmerge_memory_add(text: str, namespace: str = "graphmerge") -> str:
    """Store a note in the OKTIMAS memory layer under the graphmerge namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def graphmerge_memory_search(query: str, namespace: str = "graphmerge", k: int = 3) -> list:
    """Search OKTIMAS memory for graphmerge notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def graphmerge_get_info() -> dict:
    """Return graphmerge integration info for discovery/registry."""
    return {
        "name": "graphmerge",
        "repo": "https://github.com/INTFREE/GraphMerge",
        "license": "unverified",
        "kind": "adapter",
        "available": _GRAPHMERGE_AVAILABLE,
        "load_error": _GRAPHMERGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_graphmerge_available",
            "graphmerge_memory_add",
            "graphmerge_memory_search",
        ],
    }


__all__ = [
    "is_graphmerge_available",
    "graphmerge_memory_add",
    "graphmerge_memory_search",
    "graphmerge_get_info",
]

if _GRAPHMERGE_AVAILABLE:
    _logger.info("graphmerge adapter configured")
else:
    _logger.debug("graphmerge adapter not configured")
