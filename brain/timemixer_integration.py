"""TimeMixer integration for OKTIMAS.

TimeMixer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kwuking/timemixer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TIMEMIXER_URL',)
_TIMEMIXER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TIMEMIXER_ENDPOINT = _val
        break
_TIMEMIXER_AVAILABLE = bool(_TIMEMIXER_ENDPOINT)
_TIMEMIXER_IMPORT_ERROR = None if _TIMEMIXER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TimeMixer adapter"
)


_logger = logging.getLogger("oktimas.timemixer")


def is_timemixer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TIMEMIXER_AVAILABLE


def timemixer_memory_add(text: str, namespace: str = "timemixer") -> str:
    """Store a note in the OKTIMAS memory layer under the TimeMixer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def timemixer_memory_search(query: str, namespace: str = "timemixer", k: int = 3) -> list:
    """Search OKTIMAS memory for TimeMixer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def timemixer_get_info() -> dict:
    """Return TimeMixer integration info for discovery/registry."""
    return {
        "name": "TimeMixer",
        "repo": "https://github.com/kwuking/timemixer",
        "license": "unverified",
        "kind": "adapter",
        "available": _TIMEMIXER_AVAILABLE,
        "load_error": _TIMEMIXER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_timemixer_available",
            "timemixer_memory_add",
            "timemixer_memory_search",
        ],
    }


__all__ = [
    "is_timemixer_available",
    "timemixer_memory_add",
    "timemixer_memory_search",
    "timemixer_get_info",
]

if _TIMEMIXER_AVAILABLE:
    _logger.info("TimeMixer adapter configured")
else:
    _logger.debug("TimeMixer adapter not configured")
