"""cindy integration for OKTIMAS.

cindy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/makecindy/cindy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CINDY_URL',)
_CINDY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CINDY_ENDPOINT = _val
        break
_CINDY_AVAILABLE = bool(_CINDY_ENDPOINT)
_CINDY_IMPORT_ERROR = None if _CINDY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cindy adapter"
)


_logger = logging.getLogger("oktimas.cindy")


def is_cindy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CINDY_AVAILABLE


def cindy_memory_add(text: str, namespace: str = "cindy") -> str:
    """Store a note in the OKTIMAS memory layer under the cindy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cindy_memory_search(query: str, namespace: str = "cindy", k: int = 3) -> list:
    """Search OKTIMAS memory for cindy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cindy_get_info() -> dict:
    """Return cindy integration info for discovery/registry."""
    return {
        "name": "cindy",
        "repo": "https://github.com/makecindy/cindy",
        "license": "unverified",
        "kind": "adapter",
        "available": _CINDY_AVAILABLE,
        "load_error": _CINDY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cindy_available",
            "cindy_memory_add",
            "cindy_memory_search",
        ],
    }


__all__ = [
    "is_cindy_available",
    "cindy_memory_add",
    "cindy_memory_search",
    "cindy_get_info",
]

if _CINDY_AVAILABLE:
    _logger.info("cindy adapter configured")
else:
    _logger.debug("cindy adapter not configured")
