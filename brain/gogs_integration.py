"""gogs integration for OKTIMAS.

gogs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gogs/gogs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GOGS_URL',)
_GOGS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOGS_ENDPOINT = _val
        break
_GOGS_AVAILABLE = bool(_GOGS_ENDPOINT)
_GOGS_IMPORT_ERROR = None if _GOGS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gogs adapter"
)


_logger = logging.getLogger("oktimas.gogs")


def is_gogs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOGS_AVAILABLE


def gogs_memory_add(text: str, namespace: str = "gogs") -> str:
    """Store a note in the OKTIMAS memory layer under the gogs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gogs_memory_search(query: str, namespace: str = "gogs", k: int = 3) -> list:
    """Search OKTIMAS memory for gogs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gogs_get_info() -> dict:
    """Return gogs integration info for discovery/registry."""
    return {
        "name": "gogs",
        "repo": "https://github.com/gogs/gogs",
        "license": "unverified",
        "kind": "adapter",
        "available": _GOGS_AVAILABLE,
        "load_error": _GOGS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gogs_available",
            "gogs_memory_add",
            "gogs_memory_search",
        ],
    }


__all__ = [
    "is_gogs_available",
    "gogs_memory_add",
    "gogs_memory_search",
    "gogs_get_info",
]

if _GOGS_AVAILABLE:
    _logger.info("gogs adapter configured")
else:
    _logger.debug("gogs adapter not configured")
