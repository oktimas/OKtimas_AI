"""sfepy/sfepy integration for OKTIMAS.

sfepy/sfepy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sfepy/sfepy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SFEPY_SFEPY_URL',)
_SFEPY_SFEPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SFEPY_SFEPY_ENDPOINT = _val
        break
_SFEPY_SFEPY_AVAILABLE = bool(_SFEPY_SFEPY_ENDPOINT)
_SFEPY_SFEPY_IMPORT_ERROR = None if _SFEPY_SFEPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sfepy/sfepy adapter"
)


_logger = logging.getLogger("oktimas.sfepy_sfepy")


def is_sfepy_sfepy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SFEPY_SFEPY_AVAILABLE


def sfepy_sfepy_memory_add(text: str, namespace: str = "sfepy_sfepy") -> str:
    """Store a note in the OKTIMAS memory layer under the sfepy/sfepy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sfepy_sfepy_memory_search(query: str, namespace: str = "sfepy_sfepy", k: int = 3) -> list:
    """Search OKTIMAS memory for sfepy/sfepy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sfepy_sfepy_get_info() -> dict:
    """Return sfepy/sfepy integration info for discovery/registry."""
    return {
        "name": "sfepy/sfepy",
        "repo": "https://github.com/sfepy/sfepy",
        "license": "unverified",
        "kind": "adapter",
        "available": _SFEPY_SFEPY_AVAILABLE,
        "load_error": _SFEPY_SFEPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sfepy_sfepy_available",
            "sfepy_sfepy_memory_add",
            "sfepy_sfepy_memory_search",
        ],
    }


__all__ = [
    "is_sfepy_sfepy_available",
    "sfepy_sfepy_memory_add",
    "sfepy_sfepy_memory_search",
    "sfepy_sfepy_get_info",
]

if _SFEPY_SFEPY_AVAILABLE:
    _logger.info("sfepy/sfepy adapter configured")
else:
    _logger.debug("sfepy/sfepy adapter not configured")
