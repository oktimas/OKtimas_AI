"""sparrow integration for OKTIMAS.

sparrow (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/katanaml/sparrow

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPARROW_URL',)
_SPARROW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPARROW_ENDPOINT = _val
        break
_SPARROW_AVAILABLE = bool(_SPARROW_ENDPOINT)
_SPARROW_IMPORT_ERROR = None if _SPARROW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sparrow adapter"
)


_logger = logging.getLogger("oktimas.sparrow")


def is_sparrow_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPARROW_AVAILABLE


def sparrow_memory_add(text: str, namespace: str = "sparrow") -> str:
    """Store a note in the OKTIMAS memory layer under the sparrow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sparrow_memory_search(query: str, namespace: str = "sparrow", k: int = 3) -> list:
    """Search OKTIMAS memory for sparrow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sparrow_get_info() -> dict:
    """Return sparrow integration info for discovery/registry."""
    return {
        "name": "sparrow",
        "repo": "https://github.com/katanaml/sparrow",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPARROW_AVAILABLE,
        "load_error": _SPARROW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sparrow_available",
            "sparrow_memory_add",
            "sparrow_memory_search",
        ],
    }


__all__ = [
    "is_sparrow_available",
    "sparrow_memory_add",
    "sparrow_memory_search",
    "sparrow_get_info",
]

if _SPARROW_AVAILABLE:
    _logger.info("sparrow adapter configured")
else:
    _logger.debug("sparrow adapter not configured")
