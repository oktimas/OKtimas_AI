"""corsair integration for OKTIMAS.

corsair (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/corsairdev/corsair

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CORSAIR_URL',)
_CORSAIR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CORSAIR_ENDPOINT = _val
        break
_CORSAIR_AVAILABLE = bool(_CORSAIR_ENDPOINT)
_CORSAIR_IMPORT_ERROR = None if _CORSAIR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the corsair adapter"
)


_logger = logging.getLogger("oktimas.corsair")


def is_corsair_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CORSAIR_AVAILABLE


def corsair_memory_add(text: str, namespace: str = "corsair") -> str:
    """Store a note in the OKTIMAS memory layer under the corsair namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def corsair_memory_search(query: str, namespace: str = "corsair", k: int = 3) -> list:
    """Search OKTIMAS memory for corsair notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def corsair_get_info() -> dict:
    """Return corsair integration info for discovery/registry."""
    return {
        "name": "corsair",
        "repo": "https://github.com/corsairdev/corsair",
        "license": "unverified",
        "kind": "adapter",
        "available": _CORSAIR_AVAILABLE,
        "load_error": _CORSAIR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_corsair_available",
            "corsair_memory_add",
            "corsair_memory_search",
        ],
    }


__all__ = [
    "is_corsair_available",
    "corsair_memory_add",
    "corsair_memory_search",
    "corsair_get_info",
]

if _CORSAIR_AVAILABLE:
    _logger.info("corsair adapter configured")
else:
    _logger.debug("corsair adapter not configured")
