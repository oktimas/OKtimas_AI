"""WindTerm integration for OKTIMAS.

WindTerm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kingToolbox/WindTerm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WINDTERM_URL',)
_WINDTERM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WINDTERM_ENDPOINT = _val
        break
_WINDTERM_AVAILABLE = bool(_WINDTERM_ENDPOINT)
_WINDTERM_IMPORT_ERROR = None if _WINDTERM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WindTerm adapter"
)


_logger = logging.getLogger("oktimas.windterm")


def is_windterm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WINDTERM_AVAILABLE


def windterm_memory_add(text: str, namespace: str = "windterm") -> str:
    """Store a note in the OKTIMAS memory layer under the WindTerm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def windterm_memory_search(query: str, namespace: str = "windterm", k: int = 3) -> list:
    """Search OKTIMAS memory for WindTerm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def windterm_get_info() -> dict:
    """Return WindTerm integration info for discovery/registry."""
    return {
        "name": "WindTerm",
        "repo": "https://github.com/kingToolbox/WindTerm",
        "license": "unverified",
        "kind": "adapter",
        "available": _WINDTERM_AVAILABLE,
        "load_error": _WINDTERM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_windterm_available",
            "windterm_memory_add",
            "windterm_memory_search",
        ],
    }


__all__ = [
    "is_windterm_available",
    "windterm_memory_add",
    "windterm_memory_search",
    "windterm_get_info",
]

if _WINDTERM_AVAILABLE:
    _logger.info("WindTerm adapter configured")
else:
    _logger.debug("WindTerm adapter not configured")
