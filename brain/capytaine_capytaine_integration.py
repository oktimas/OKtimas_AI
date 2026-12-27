"""capytaine/capytaine integration for OKTIMAS.

capytaine/capytaine (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/capytaine/capytaine

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CAPYTAINE_CAPYTAINE_URL',)
_CAPYTAINE_CAPYTAINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CAPYTAINE_CAPYTAINE_ENDPOINT = _val
        break
_CAPYTAINE_CAPYTAINE_AVAILABLE = bool(_CAPYTAINE_CAPYTAINE_ENDPOINT)
_CAPYTAINE_CAPYTAINE_IMPORT_ERROR = None if _CAPYTAINE_CAPYTAINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the capytaine/capytaine adapter"
)


_logger = logging.getLogger("oktimas.capytaine_capytaine")


def is_capytaine_capytaine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CAPYTAINE_CAPYTAINE_AVAILABLE


def capytaine_capytaine_memory_add(text: str, namespace: str = "capytaine_capytaine") -> str:
    """Store a note in the OKTIMAS memory layer under the capytaine/capytaine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def capytaine_capytaine_memory_search(query: str, namespace: str = "capytaine_capytaine", k: int = 3) -> list:
    """Search OKTIMAS memory for capytaine/capytaine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def capytaine_capytaine_get_info() -> dict:
    """Return capytaine/capytaine integration info for discovery/registry."""
    return {
        "name": "capytaine/capytaine",
        "repo": "https://github.com/capytaine/capytaine",
        "license": "unverified",
        "kind": "adapter",
        "available": _CAPYTAINE_CAPYTAINE_AVAILABLE,
        "load_error": _CAPYTAINE_CAPYTAINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_capytaine_capytaine_available",
            "capytaine_capytaine_memory_add",
            "capytaine_capytaine_memory_search",
        ],
    }


__all__ = [
    "is_capytaine_capytaine_available",
    "capytaine_capytaine_memory_add",
    "capytaine_capytaine_memory_search",
    "capytaine_capytaine_get_info",
]

if _CAPYTAINE_CAPYTAINE_AVAILABLE:
    _logger.info("capytaine/capytaine adapter configured")
else:
    _logger.debug("capytaine/capytaine adapter not configured")
