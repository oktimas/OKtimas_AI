"""multica integration for OKTIMAS.

multica (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/multica-ai/multica

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MULTICA_URL',)
_MULTICA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MULTICA_ENDPOINT = _val
        break
_MULTICA_AVAILABLE = bool(_MULTICA_ENDPOINT)
_MULTICA_IMPORT_ERROR = None if _MULTICA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the multica adapter"
)


_logger = logging.getLogger("oktimas.multica")


def is_multica_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MULTICA_AVAILABLE


def multica_memory_add(text: str, namespace: str = "multica") -> str:
    """Store a note in the OKTIMAS memory layer under the multica namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def multica_memory_search(query: str, namespace: str = "multica", k: int = 3) -> list:
    """Search OKTIMAS memory for multica notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def multica_get_info() -> dict:
    """Return multica integration info for discovery/registry."""
    return {
        "name": "multica",
        "repo": "https://github.com/multica-ai/multica",
        "license": "unverified",
        "kind": "adapter",
        "available": _MULTICA_AVAILABLE,
        "load_error": _MULTICA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_multica_available",
            "multica_memory_add",
            "multica_memory_search",
        ],
    }


__all__ = [
    "is_multica_available",
    "multica_memory_add",
    "multica_memory_search",
    "multica_get_info",
]

if _MULTICA_AVAILABLE:
    _logger.info("multica adapter configured")
else:
    _logger.debug("multica adapter not configured")
