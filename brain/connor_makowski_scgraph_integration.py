"""connor-makowski/scgraph integration for OKTIMAS.

connor-makowski/scgraph (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/connor-makowski/scgraph

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CONNOR_MAKOWSKI_SCGRAPH_URL',)
_CONNOR_MAKOWSKI_SCGRAPH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CONNOR_MAKOWSKI_SCGRAPH_ENDPOINT = _val
        break
_CONNOR_MAKOWSKI_SCGRAPH_AVAILABLE = bool(_CONNOR_MAKOWSKI_SCGRAPH_ENDPOINT)
_CONNOR_MAKOWSKI_SCGRAPH_IMPORT_ERROR = None if _CONNOR_MAKOWSKI_SCGRAPH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the connor-makowski/scgraph adapter"
)


_logger = logging.getLogger("oktimas.connor_makowski_scgraph")


def is_connor_makowski_scgraph_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CONNOR_MAKOWSKI_SCGRAPH_AVAILABLE


def connor_makowski_scgraph_memory_add(text: str, namespace: str = "connor_makowski_scgraph") -> str:
    """Store a note in the OKTIMAS memory layer under the connor-makowski/scgraph namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def connor_makowski_scgraph_memory_search(query: str, namespace: str = "connor_makowski_scgraph", k: int = 3) -> list:
    """Search OKTIMAS memory for connor-makowski/scgraph notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def connor_makowski_scgraph_get_info() -> dict:
    """Return connor-makowski/scgraph integration info for discovery/registry."""
    return {
        "name": "connor-makowski/scgraph",
        "repo": "https://github.com/connor-makowski/scgraph",
        "license": "unverified",
        "kind": "adapter",
        "available": _CONNOR_MAKOWSKI_SCGRAPH_AVAILABLE,
        "load_error": _CONNOR_MAKOWSKI_SCGRAPH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_connor_makowski_scgraph_available",
            "connor_makowski_scgraph_memory_add",
            "connor_makowski_scgraph_memory_search",
        ],
    }


__all__ = [
    "is_connor_makowski_scgraph_available",
    "connor_makowski_scgraph_memory_add",
    "connor_makowski_scgraph_memory_search",
    "connor_makowski_scgraph_get_info",
]

if _CONNOR_MAKOWSKI_SCGRAPH_AVAILABLE:
    _logger.info("connor-makowski/scgraph adapter configured")
else:
    _logger.debug("connor-makowski/scgraph adapter not configured")
