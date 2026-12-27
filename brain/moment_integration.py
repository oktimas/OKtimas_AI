"""MOMENT integration for OKTIMAS.

MOMENT (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/moment-timeseries-foundation-model/moment

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOMENT_URL',)
_MOMENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOMENT_ENDPOINT = _val
        break
_MOMENT_AVAILABLE = bool(_MOMENT_ENDPOINT)
_MOMENT_IMPORT_ERROR = None if _MOMENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MOMENT adapter"
)


_logger = logging.getLogger("oktimas.moment")


def is_moment_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOMENT_AVAILABLE


def moment_memory_add(text: str, namespace: str = "moment") -> str:
    """Store a note in the OKTIMAS memory layer under the MOMENT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def moment_memory_search(query: str, namespace: str = "moment", k: int = 3) -> list:
    """Search OKTIMAS memory for MOMENT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def moment_get_info() -> dict:
    """Return MOMENT integration info for discovery/registry."""
    return {
        "name": "MOMENT",
        "repo": "https://github.com/moment-timeseries-foundation-model/moment",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOMENT_AVAILABLE,
        "load_error": _MOMENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_moment_available",
            "moment_memory_add",
            "moment_memory_search",
        ],
    }


__all__ = [
    "is_moment_available",
    "moment_memory_add",
    "moment_memory_search",
    "moment_get_info",
]

if _MOMENT_AVAILABLE:
    _logger.info("MOMENT adapter configured")
else:
    _logger.debug("MOMENT adapter not configured")
