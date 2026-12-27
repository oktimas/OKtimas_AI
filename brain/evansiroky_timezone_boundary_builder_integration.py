"""evansiroky/timezone-boundary-builder integration for OKTIMAS.

evansiroky/timezone-boundary-builder (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/evansiroky/timezone-boundary-builder

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EVANSIROKY_TIMEZONE_BOUNDARY_BUILDER_URL',)
_EVANSIROKY_TIMEZONE_BOUNDARY_BUILDER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EVANSIROKY_TIMEZONE_BOUNDARY_BUILDER_ENDPOINT = _val
        break
_EVANSIROKY_TIMEZONE_BOUNDARY_BUILDER_AVAILABLE = bool(_EVANSIROKY_TIMEZONE_BOUNDARY_BUILDER_ENDPOINT)
_EVANSIROKY_TIMEZONE_BOUNDARY_BUILDER_IMPORT_ERROR = None if _EVANSIROKY_TIMEZONE_BOUNDARY_BUILDER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the evansiroky/timezone-boundary-builder adapter"
)


_logger = logging.getLogger("oktimas.evansiroky_timezone_boundary_builder")


def is_evansiroky_timezone_boundary_builder_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EVANSIROKY_TIMEZONE_BOUNDARY_BUILDER_AVAILABLE


def evansiroky_timezone_boundary_builder_memory_add(text: str, namespace: str = "evansiroky_timezone_boundary_builder") -> str:
    """Store a note in the OKTIMAS memory layer under the evansiroky/timezone-boundary-builder namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def evansiroky_timezone_boundary_builder_memory_search(query: str, namespace: str = "evansiroky_timezone_boundary_builder", k: int = 3) -> list:
    """Search OKTIMAS memory for evansiroky/timezone-boundary-builder notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def evansiroky_timezone_boundary_builder_get_info() -> dict:
    """Return evansiroky/timezone-boundary-builder integration info for discovery/registry."""
    return {
        "name": "evansiroky/timezone-boundary-builder",
        "repo": "https://github.com/evansiroky/timezone-boundary-builder",
        "license": "unverified",
        "kind": "adapter",
        "available": _EVANSIROKY_TIMEZONE_BOUNDARY_BUILDER_AVAILABLE,
        "load_error": _EVANSIROKY_TIMEZONE_BOUNDARY_BUILDER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_evansiroky_timezone_boundary_builder_available",
            "evansiroky_timezone_boundary_builder_memory_add",
            "evansiroky_timezone_boundary_builder_memory_search",
        ],
    }


__all__ = [
    "is_evansiroky_timezone_boundary_builder_available",
    "evansiroky_timezone_boundary_builder_memory_add",
    "evansiroky_timezone_boundary_builder_memory_search",
    "evansiroky_timezone_boundary_builder_get_info",
]

if _EVANSIROKY_TIMEZONE_BOUNDARY_BUILDER_AVAILABLE:
    _logger.info("evansiroky/timezone-boundary-builder adapter configured")
else:
    _logger.debug("evansiroky/timezone-boundary-builder adapter not configured")
