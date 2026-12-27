"""scorecardpy integration for OKTIMAS.

scorecardpy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/shichenxie/scorecardpy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SCORECARDPY_URL',)
_SCORECARDPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCORECARDPY_ENDPOINT = _val
        break
_SCORECARDPY_AVAILABLE = bool(_SCORECARDPY_ENDPOINT)
_SCORECARDPY_IMPORT_ERROR = None if _SCORECARDPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the scorecardpy adapter"
)


_logger = logging.getLogger("oktimas.scorecardpy")


def is_scorecardpy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCORECARDPY_AVAILABLE


def scorecardpy_memory_add(text: str, namespace: str = "scorecardpy") -> str:
    """Store a note in the OKTIMAS memory layer under the scorecardpy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scorecardpy_memory_search(query: str, namespace: str = "scorecardpy", k: int = 3) -> list:
    """Search OKTIMAS memory for scorecardpy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scorecardpy_get_info() -> dict:
    """Return scorecardpy integration info for discovery/registry."""
    return {
        "name": "scorecardpy",
        "repo": "https://github.com/shichenxie/scorecardpy",
        "license": "unverified",
        "kind": "adapter",
        "available": _SCORECARDPY_AVAILABLE,
        "load_error": _SCORECARDPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_scorecardpy_available",
            "scorecardpy_memory_add",
            "scorecardpy_memory_search",
        ],
    }


__all__ = [
    "is_scorecardpy_available",
    "scorecardpy_memory_add",
    "scorecardpy_memory_search",
    "scorecardpy_get_info",
]

if _SCORECARDPY_AVAILABLE:
    _logger.info("scorecardpy adapter configured")
else:
    _logger.debug("scorecardpy adapter not configured")
