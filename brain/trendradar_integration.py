"""TrendRadar integration for OKTIMAS.

TrendRadar (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sansan0/trendradar

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRENDRADAR_URL',)
_TRENDRADAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRENDRADAR_ENDPOINT = _val
        break
_TRENDRADAR_AVAILABLE = bool(_TRENDRADAR_ENDPOINT)
_TRENDRADAR_IMPORT_ERROR = None if _TRENDRADAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TrendRadar adapter"
)


_logger = logging.getLogger("oktimas.trendradar")


def is_trendradar_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRENDRADAR_AVAILABLE


def trendradar_memory_add(text: str, namespace: str = "trendradar") -> str:
    """Store a note in the OKTIMAS memory layer under the TrendRadar namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trendradar_memory_search(query: str, namespace: str = "trendradar", k: int = 3) -> list:
    """Search OKTIMAS memory for TrendRadar notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trendradar_get_info() -> dict:
    """Return TrendRadar integration info for discovery/registry."""
    return {
        "name": "TrendRadar",
        "repo": "https://github.com/sansan0/trendradar",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRENDRADAR_AVAILABLE,
        "load_error": _TRENDRADAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_trendradar_available",
            "trendradar_memory_add",
            "trendradar_memory_search",
        ],
    }


__all__ = [
    "is_trendradar_available",
    "trendradar_memory_add",
    "trendradar_memory_search",
    "trendradar_get_info",
]

if _TRENDRADAR_AVAILABLE:
    _logger.info("TrendRadar adapter configured")
else:
    _logger.debug("TrendRadar adapter not configured")
