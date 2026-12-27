"""Flagsmith integration for OKTIMAS.

Flagsmith (unverified) [737] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Flagsmith/flagsmith

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FLAGSMITH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLAGSMITH_ENDPOINT = _val
        break
_FLAGSMITH_AVAILABLE = bool(_FLAGSMITH_ENDPOINT)
_FLAGSMITH_IMPORT_ERROR = None if _FLAGSMITH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Flagsmith adapter"
)


_logger = logging.getLogger("oktimas.flagsmith")


def is_flagsmith_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLAGSMITH_AVAILABLE


def flagsmith_memory_add(text: str, namespace: str = "flagsmith") -> str:
    """Store a note in the OKTIMAS memory layer under the Flagsmith namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def flagsmith_memory_search(query: str, namespace: str = "flagsmith", k: int = 3) -> list:
    """Search OKTIMAS memory for Flagsmith notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def flagsmith_get_info() -> dict:
    """Return Flagsmith integration info for discovery/registry."""
    return {
        "name": "Flagsmith",
        "repo": "https://github.com/Flagsmith/flagsmith",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLAGSMITH_AVAILABLE,
        "load_error": _FLAGSMITH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_flagsmith_available",
            "flagsmith_memory_add",
            "flagsmith_memory_search",
        ],
    }


__all__ = [
    "is_flagsmith_available",
    "flagsmith_memory_add",
    "flagsmith_memory_search",
    "flagsmith_get_info",
]

if _FLAGSMITH_AVAILABLE:
    _logger.info("Flagsmith adapter configured")
else:
    _logger.debug("Flagsmith adapter not configured")
