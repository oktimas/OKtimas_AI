"""maige integration for OKTIMAS.

maige (AGPL-3.0) [67] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/RubricLab/maige

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAIGE_URL',)
_MAIGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAIGE_ENDPOINT = _val
        break
_MAIGE_AVAILABLE = bool(_MAIGE_ENDPOINT)
_MAIGE_IMPORT_ERROR = None if _MAIGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the maige adapter"
)


_logger = logging.getLogger("oktimas.maige")


def is_maige_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAIGE_AVAILABLE


def maige_memory_add(text: str, namespace: str = "maige") -> str:
    """Store a note in the OKTIMAS memory layer under the maige namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def maige_memory_search(query: str, namespace: str = "maige", k: int = 3) -> list:
    """Search OKTIMAS memory for maige notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def maige_get_info() -> dict:
    """Return maige integration info for discovery/registry."""
    return {
        "name": "maige",
        "repo": "https://github.com/RubricLab/maige",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _MAIGE_AVAILABLE,
        "load_error": _MAIGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_maige_available",
            "maige_memory_add",
            "maige_memory_search",
        ],
    }


__all__ = [
    "is_maige_available",
    "maige_memory_add",
    "maige_memory_search",
    "maige_get_info",
]

if _MAIGE_AVAILABLE:
    _logger.info("maige adapter configured")
else:
    _logger.debug("maige adapter not configured")
