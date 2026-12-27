"""firecrawl integration for OKTIMAS.

firecrawl (license AGPL-3.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/firecrawl/firecrawl

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FIRECRAWL_FIRECRAWL_URL',)
_FIRECRAWL_FIRECRAWL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FIRECRAWL_FIRECRAWL_ENDPOINT = _val
        break
_FIRECRAWL_FIRECRAWL_AVAILABLE = bool(_FIRECRAWL_FIRECRAWL_ENDPOINT)
_FIRECRAWL_FIRECRAWL_IMPORT_ERROR = None if _FIRECRAWL_FIRECRAWL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the firecrawl adapter"
)


_logger = logging.getLogger("oktimas.firecrawl_firecrawl")


def is_firecrawl_firecrawl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FIRECRAWL_FIRECRAWL_AVAILABLE


def firecrawl_firecrawl_memory_add(text: str, namespace: str = "firecrawl_firecrawl") -> str:
    """Store a note in the OKTIMAS memory layer under the firecrawl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def firecrawl_firecrawl_memory_search(query: str, namespace: str = "firecrawl_firecrawl", k: int = 3) -> list:
    """Search OKTIMAS memory for firecrawl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def firecrawl_firecrawl_get_info() -> dict:
    """Return firecrawl integration info for discovery/registry."""
    return {
        "name": "firecrawl",
        "repo": "https://github.com/firecrawl/firecrawl",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _FIRECRAWL_FIRECRAWL_AVAILABLE,
        "load_error": _FIRECRAWL_FIRECRAWL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_firecrawl_firecrawl_available",
            "firecrawl_firecrawl_memory_add",
            "firecrawl_firecrawl_memory_search",
        ],
    }


__all__ = [
    "is_firecrawl_firecrawl_available",
    "firecrawl_firecrawl_memory_add",
    "firecrawl_firecrawl_memory_search",
    "firecrawl_firecrawl_get_info",
]

if _FIRECRAWL_FIRECRAWL_AVAILABLE:
    _logger.info("firecrawl adapter configured")
else:
    _logger.debug("firecrawl adapter not configured")
