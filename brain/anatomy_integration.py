"""anatomy integration for OKTIMAS.

anatomy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wheresryan22/anatomy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANATOMY_URL',)
_ANATOMY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANATOMY_ENDPOINT = _val
        break
_ANATOMY_AVAILABLE = bool(_ANATOMY_ENDPOINT)
_ANATOMY_IMPORT_ERROR = None if _ANATOMY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the anatomy adapter"
)


_logger = logging.getLogger("oktimas.anatomy")


def is_anatomy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANATOMY_AVAILABLE


def anatomy_memory_add(text: str, namespace: str = "anatomy") -> str:
    """Store a note in the OKTIMAS memory layer under the anatomy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anatomy_memory_search(query: str, namespace: str = "anatomy", k: int = 3) -> list:
    """Search OKTIMAS memory for anatomy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anatomy_get_info() -> dict:
    """Return anatomy integration info for discovery/registry."""
    return {
        "name": "anatomy",
        "repo": "https://github.com/wheresryan22/anatomy",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANATOMY_AVAILABLE,
        "load_error": _ANATOMY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_anatomy_available",
            "anatomy_memory_add",
            "anatomy_memory_search",
        ],
    }


__all__ = [
    "is_anatomy_available",
    "anatomy_memory_add",
    "anatomy_memory_search",
    "anatomy_get_info",
]

if _ANATOMY_AVAILABLE:
    _logger.info("anatomy adapter configured")
else:
    _logger.debug("anatomy adapter not configured")
